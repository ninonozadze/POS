from decimal import Decimal
from typing import List
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class ComboCampaign(CampaignStrategy):
    """Applies a discount if certain products are bought together"""

    def __init__(self, product_ids: List[UUID], discount_percentage: Decimal):
        self.product_ids = set(product_ids)
        self.discount_percentage = discount_percentage / Decimal("100.00")

    def apply(self, receipt: Receipt) -> None:
        if self.product_ids.issubset({item.product_id for item in receipt.items}):
            discount = receipt.total_price * self.discount_percentage
            receipt.apply_discount(discount)
