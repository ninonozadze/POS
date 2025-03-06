from typing import Dict, List, Optional
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class CampaignManager:
    """Manages and applies multiple campaigns"""

    def __init__(self) -> None:
        self.campaigns: Dict[UUID, CampaignStrategy] = {}

    def register_campaign(self, campaign: CampaignStrategy) -> UUID:
        """Registers a new campaign and returns its ID"""
        self.campaigns[campaign.id] = campaign
        return campaign.id

    def get_campaign(self, campaign_id: UUID) -> Optional[CampaignStrategy]:
        """Get a campaign by ID"""
        return self.campaigns.get(campaign_id)

    def deactivate_campaign(self, campaign_id: UUID) -> bool:
        """Deactivate a campaign by ID"""
        if campaign_id in self.campaigns:
            self.campaigns[campaign_id].deactivate()
            return True
        return False

    def list_active_campaigns(self) -> List[CampaignStrategy]:
        """List only active and valid campaigns"""
        return [campaign for campaign in self.campaigns.values()
                if campaign.is_valid()]

    def apply_campaigns(self, receipt: Receipt) -> None:
        """Applies all active and valid campaigns to a receipt"""
        # First calculate regular receipt totals
        receipt.recalculate_totals()

        # Then apply campaigns
        active_campaigns = self.list_active_campaigns()
        for campaign in active_campaigns:
            campaign.apply(receipt)

        # Recalculate totals after applying all campaigns
        receipt.recalculate_totals()