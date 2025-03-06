from decimal import Decimal
from typing import List
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class DiscountCampaign(CampaignStrategy):
    """Applies a percentage discount to specific products or the whole receipt"""

    def __init__(self, product_ids: List[UUID], discount_percentage: Decimal):
        self.product_ids = product_ids
        self.discount_percentage = discount_percentage / Decimal("100")

    def apply(self, receipt: Receipt) -> None:
        total_discount = Decimal("0.00")
        for item in receipt.items:
            if item.product_id in self.product_ids:
                item_discount = item.total_price * self.discount_percentage
                item.discount += item_discount
                item.final_price -= item_discount
                total_discount += item_discount

        receipt.apply_discount(total_discount)
