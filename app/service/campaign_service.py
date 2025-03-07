from datetime import datetime
from typing import Any, List, Optional
from uuid import UUID

from app.domain.campaigns.campaign_factory import CampaignFactory
from app.domain.campaigns.campaign_manager import CampaignManager
from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt
from app.infra.repositories.campaign_repository import CampaignRepository


class CampaignService:

    def __init__(self, campaign_repository: CampaignRepository):
        self.campaign_repository = campaign_repository
        self.manager = CampaignManager(campaign_repository)

    def create_campaign(
            self,
            campaign_type: str,
            name: str,
            start_date: Optional[datetime] = None,
            end_date: Optional[datetime] = None,
            **kwargs: Any
    ) -> UUID:
        if start_date is None:
            start_date = datetime.now()

        campaign = CampaignFactory.create_campaign(
            campaign_type=campaign_type,
            name=name,
            start_date=start_date,
            end_date=end_date,
            **kwargs
        )

        return self.manager.register_campaign(campaign)

    def get_campaign(self, campaign_id: UUID) -> Optional[CampaignStrategy]:
        return self.manager.get_campaign(campaign_id)

    def deactivate_campaign(self, campaign_id: UUID) -> bool:
        return self.manager.deactivate_campaign(campaign_id)

    def delete_campaign(self, campaign_id: UUID) -> bool:
        return self.manager.delete_campaign(campaign_id)

    def list_active_campaigns(self) -> List[CampaignStrategy]:
        return self.manager.list_active_campaigns()

    def list_all_campaigns(self) -> List[CampaignStrategy]:
        return self.campaign_repository.get_all_campaigns()

    def apply_campaigns_to_receipt(self, receipt: Receipt) -> Receipt:
        if receipt.is_closed:
            return receipt

        original_total = receipt.total_price

        self.manager.apply_campaigns(receipt)

        return receipt

    def create_buy_n_get_n_campaign(
            self,
            name: str,
            product_id: UUID,
            required_quantity: int,
            start_date: Optional[datetime] = None,
            end_date: Optional[datetime] = None
    ) -> UUID:
        """Helper method to create a BuyNGetN campaign"""
        return self.create_campaign(
            campaign_type="buy_n_get_n",
            name=name,
            start_date=start_date,
            end_date=end_date,
            product_id=product_id,
            required_quantity=required_quantity
        )

    def create_combo_campaign(
            self,
            name: str,
            product_ids: List[UUID],
            discount_percentage: float,
            start_date: Optional[datetime] = None,
            end_date: Optional[datetime] = None
    ) -> UUID:
        return self.create_campaign(
            campaign_type="combo",
            name=name,
            start_date=start_date,
            end_date=end_date,
            product_ids=product_ids,
            discount_percentage=discount_percentage
        )

    def create_product_discount_campaign(
            self,
            name: str,
            product_ids: List[UUID],
            discount_percentage: float,
            start_date: Optional[datetime] = None,
            end_date: Optional[datetime] = None
    ) -> UUID:
        return self.create_campaign(
            campaign_type="discount",
            name=name,
            start_date=start_date,
            end_date=end_date,
            product_ids=product_ids,
            discount_percentage=discount_percentage
        )

    def create_threshold_discount_campaign(
            self,
            name: str,
            threshold_amount: float,
            threshold_discount_percentage: float,
            start_date: Optional[datetime] = None,
            end_date: Optional[datetime] = None
    ) -> UUID:
        return self.create_campaign(
            campaign_type="discount",
            name=name,
            start_date=start_date,
            end_date=end_date,
            threshold_amount=threshold_amount,
            threshold_discount_percentage=threshold_discount_percentage
        )
