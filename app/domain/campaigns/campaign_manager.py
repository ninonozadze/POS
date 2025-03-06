from typing import List

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class CampaignManager:
    """Manages and applies multiple campaigns"""

    def __init__(self) -> None:
        self.campaigns: List[CampaignStrategy] = []

    def register_campaign(self, campaign: CampaignStrategy) -> None:
        """Registers a new campaign"""
        self.campaigns.append(campaign)

    def apply_campaigns(self, receipt: Receipt) -> None:
        """Applies all registered campaigns to a receipt"""
        for campaign in self.campaigns:
            campaign.apply(receipt)
