from typing import Dict, List, Optional
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt
from app.infra.repositories.campaign_repository import CampaignRepository


class CampaignManager:
    def __init__(self, campaign_repository: CampaignRepository) -> None:
        self.campaign_repository = campaign_repository
        self.campaigns_cache: Dict[UUID, CampaignStrategy] = {}
        self._refresh_cache()

    def _refresh_cache(self) -> None:
        self.campaigns_cache = {}
        for campaign in self.campaign_repository.get_all_campaigns():
            self.campaigns_cache[campaign.id] = campaign

    def register_campaign(self, campaign: CampaignStrategy) -> UUID:
        self.campaign_repository.save_campaign(campaign)
        self.campaigns_cache[campaign.id] = campaign
        return campaign.id

    def get_campaign(self, campaign_id: UUID) -> Optional[CampaignStrategy]:
        if campaign_id in self.campaigns_cache:
            return self.campaigns_cache[campaign_id]

        campaign = self.campaign_repository.get_campaign(campaign_id)
        if campaign:
            self.campaigns_cache[campaign.id] = campaign

        return campaign

    def deactivate_campaign(self, campaign_id: UUID) -> bool:
        campaign = self.get_campaign(campaign_id)
        if not campaign:
            return False

        campaign.deactivate()
        self.campaign_repository.save_campaign(campaign)
        return True

    def list_active_campaigns(self) -> List[CampaignStrategy]:
       return self.campaign_repository.get_active_campaigns()

    def apply_campaigns(self, receipt: Receipt) -> None:
        receipt.recalculate_totals()

        active_campaigns = self.list_active_campaigns()

        for campaign in active_campaigns:
            campaign.apply(receipt)

        receipt.recalculate_totals()

    def delete_campaign(self, campaign_id: UUID) -> bool:
        if campaign_id in self.campaigns_cache:
            del self.campaigns_cache[campaign_id]

        return self.campaign_repository.delete_campaign(campaign_id)

    def update_campaign(self, campaign: CampaignStrategy) -> bool:
        result = self.campaign_repository.save_campaign(campaign)

        if result:
            self.campaigns_cache[campaign.id] = campaign
            return True

        return False