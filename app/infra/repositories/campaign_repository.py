import json
from datetime import datetime
from sqlite3 import Connection
from typing import Any, Callable, Dict, List, Optional
from uuid import UUID

from app.domain.campaigns.buy_n_get_n import BuyNGetNCampaign
from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.campaigns.combo_campaign import ComboCampaign
from app.domain.campaigns.discount_campaign import DiscountCampaign
from app.infra.repositories.base_repository import BaseRepository


class CampaignRepository(BaseRepository):
    def __init__(self, connection_factory: Callable[[], Connection]):
        super().__init__(connection_factory, "campaigns")

    def create_table(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS campaigns (
            id TEXT NOT NULL PRIMARY KEY,
            name TEXT NOT NULL,
            campaign_type TEXT NOT NULL,
            is_active BOOLEAN NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,

            -- Extra data stored as JSON
            data TEXT NOT NULL
        )
        """
        with self.get_connection() as conn:
            conn.execute(query)

    def save_campaign(self, campaign: CampaignStrategy) -> Optional[int]:
        campaign_data = self._serialize_campaign(campaign)

        existing = self._read(str(campaign.id))

        if existing:
            updates = {
                "name": campaign.name,
                "is_active": campaign.is_active,
                "end_date": campaign.end_date.isoformat() if campaign.end_date else
                None,
                "updated_at": campaign.updated_at.isoformat(),
                "data": json.dumps(campaign_data)
            }
            self._update(str(campaign.id), updates)
            return 1
        else:
            return self._create(
                ("id", "name", "campaign_type", "is_active", "start_date",
                 "end_date", "created_at", "updated_at", "data"),
                (
                    str(campaign.id),
                    campaign.name,
                    campaign.__class__.__name__,
                    campaign.is_active,
                    campaign.start_date.isoformat(),
                    campaign.end_date.isoformat() if campaign.end_date else None,
                    campaign.created_at.isoformat(),
                    campaign.updated_at.isoformat(),
                    json.dumps(campaign_data)
                )
            )

    def get_campaign(self, campaign_id: UUID) -> Optional[CampaignStrategy]:
        row = self._read(str(campaign_id))
        if not row:
            return None

        return self._deserialize_campaign(row)

    def get_all_campaigns(self) -> List[CampaignStrategy]:
        rows = self._list_all()
        return [self._deserialize_campaign(row) for row in rows]

    def get_active_campaigns(self) -> List[CampaignStrategy]:
        query = f"""
        SELECT * FROM {self.table_name} 
        WHERE is_active = 1 
        AND start_date <= ? 
        AND (end_date IS NULL OR end_date >= ?)
        """

        now = datetime.now().isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (now, now)).fetchall()

        return [self._deserialize_campaign(row) for row in rows]

    def delete_campaign(self, campaign_id: UUID) -> bool:
        query = f"DELETE FROM {self.table_name} WHERE id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (str(campaign_id),))
            return cursor.rowcount > 0

    def _serialize_campaign(self, campaign: CampaignStrategy) -> Dict[str, Any]:
        data: Dict[str, Any] = {}

        if isinstance(campaign, BuyNGetNCampaign):
            if campaign.product_id is not None:
                data = {
                    "product_id": str(campaign.product_id),
                    "required_quantity": campaign.required_quantity
                }
        elif isinstance(campaign, ComboCampaign):
            data = {
                "product_ids": [str(pid) for pid in campaign.product_ids],
                "discount_percentage": campaign.discount_percentage
            }
        elif isinstance(campaign, DiscountCampaign):
            # Create a base dictionary with product_ids (or empty list)
            data = {
                "product_ids": [str(pid) for pid in
                                campaign.product_ids] if campaign.product_ids else []
            }

            # Add discount_percentage if it exists
            if campaign.discount_percentage is not None:
                data["discount_percentage"] = campaign.discount_percentage

            # Add threshold values if they exist
            if campaign.threshold_amount is not None:
                data["threshold_amount"] = campaign.threshold_amount

            if campaign.threshold_discount_percentage is not None:
                data[
                    "threshold_discount_percentage"] = (
                    campaign.threshold_discount_percentage)

        return data

    def _deserialize_campaign(self, row: Dict[str, Any]) -> CampaignStrategy:
        campaign_type = row['campaign_type']
        campaign_data = json.loads(row['data'])
        campaign: CampaignStrategy

        if campaign_type == "BuyNGetNCampaign":
            campaign = BuyNGetNCampaign(
                name=row['name'],
                product_id=UUID(campaign_data['product_id']),
                required_quantity=campaign_data['required_quantity'],
                start_date=datetime.fromisoformat(row['start_date']),
                end_date=datetime.fromisoformat(row['end_date']) if row[
                    'end_date'] else None
            )
        elif campaign_type == "ComboCampaign":
            # Convert discount back to percentage (0-100)
            discount_percentage = campaign_data[
                                      'discount_percentage'] * 100 if campaign_data.get(
                'discount_percentage') is not None else 0.0

            campaign = ComboCampaign(
                name=row['name'],
                product_ids=[UUID(pid) for pid in campaign_data['product_ids']],
                discount_percentage=discount_percentage,
                start_date=datetime.fromisoformat(row['start_date']),
                end_date=datetime.fromisoformat(row['end_date']) if row[
                    'end_date'] else None
            )
        elif campaign_type == "DiscountCampaign":
            product_ids = [UUID(pid) for pid in
                           campaign_data['product_ids']] if campaign_data.get(
                'product_ids') else None

            discount_percentage = None
            if campaign_data.get('discount_percentage') is not None:
                discount_percentage = campaign_data['discount_percentage'] * 100

            threshold_discount_percentage = None
            if campaign_data.get('threshold_discount_percentage') is not None:
                threshold_discount_percentage = (campaign_data[
                                                    'threshold_discount_percentage']
                                                 * 100)

            campaign = DiscountCampaign(
                name=row['name'],
                start_date=datetime.fromisoformat(row['start_date']),
                end_date=datetime.fromisoformat(row['end_date']) if row[
                    'end_date'] else None,
                product_ids=product_ids,
                discount_percentage=discount_percentage,
                threshold_amount=campaign_data.get('threshold_amount'),
                threshold_discount_percentage=threshold_discount_percentage
            )
        else:
            raise ValueError(f"Unknown campaign type: {campaign_type}")

        campaign.id = UUID(row['id'])
        campaign.is_active = bool(row['is_active'])
        campaign.created_at = datetime.fromisoformat(row['created_at'])
        campaign.updated_at = datetime.fromisoformat(row['updated_at'])

        return campaign
