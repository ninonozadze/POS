from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class ComboCampaign(CampaignStrategy):
    """Applies a discount to the entire receipt
    if certain products are bought together"""

    def __init__(self,
                 name: str,
                 product_ids: List[UUID],
                 discount_percentage: Decimal,
                 start_date: datetime = datetime.now(),
                 end_date: Optional[datetime] = None):
        super().__init__(name, start_date, end_date)

        # Validate parameters
        if len(product_ids) < 2:
            raise ValueError("Combo must include at least two products")

        if discount_percentage <= Decimal("0") or discount_percentage > Decimal("100"):
            raise ValueError("Discount percentage must be between 0 and 100")

        self.product_ids = set(product_ids)
        self.discount_percentage = discount_percentage / Decimal("100.00")

    def apply(self, receipt: Receipt) -> None:
        """
        Apply a discount to the entire receipt if all combo products are present
        """
        if not self.is_valid():
            return

        # Get all product IDs in the receipt
        receipt_product_ids = {item.product_id for item in receipt.items}

        # Check if all combo products are in the receipt
        if not self.product_ids.issubset(receipt_product_ids):
            # Not all combo products are present, so don't apply discount
            return

        # All combo products are present, apply discount to the entire receipt
        receipt_total = receipt.total_price
        discount_amount = receipt_total * self.discount_percentage

        # Apply the discount to the entire receipt
        current_discount = receipt.discount
        receipt.apply_discount(current_discount + discount_amount)

        # Update all items proportionally
        for item in receipt.items:
            item_proportion = item.total_price / receipt_total
            item_discount = discount_amount * item_proportion
            item.discount += item_discount
            item.final_price = item.total_price - item.discount