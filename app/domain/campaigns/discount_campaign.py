from datetime import datetime
from typing import List, Optional
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class DiscountCampaign(CampaignStrategy):
    """Campaign that can apply product-specific discounts
    or threshold-based discounts to the entire receipt"""

    def __init__(self,
                 name: str,
                 start_date: datetime = datetime.now(),
                 end_date: Optional[datetime] = None,
                 product_ids: Optional[List[UUID]] = None,
                 discount_percentage: Optional[float] = None,
                 threshold_amount: Optional[float] = None,
                 threshold_discount_percentage: Optional[float] = None):
        super().__init__(name, start_date, end_date)

        # At least one discount mechanism must be specified
        if (product_ids is None or not product_ids) and threshold_amount is None:
            raise ValueError("Either product IDs or threshold amount must be specified")

        # Product-specific discount
        self.product_ids: List[UUID] = product_ids if product_ids is not None else []
        # Convert from percentage (0-100) to decimal (0.0-1.0)
        self.discount_percentage: Optional[
            float] = discount_percentage / 100 if discount_percentage is not None \
            else None

        # Threshold-based discount
        self.threshold_amount: Optional[float] = threshold_amount
        self.threshold_discount_percentage: Optional[
            float] = threshold_discount_percentage / 100 if (
                threshold_discount_percentage is not None) else None

    def apply(self, receipt: Receipt) -> None:
        """Apply discounts to the receipt"""
        if not self.is_valid():
            return

        if self.product_ids and self.discount_percentage is not None:
            self._apply_product_discount(receipt)

        if (self.threshold_amount is not None and
                self.threshold_discount_percentage is not None and
                receipt.total_price >= self.threshold_amount):
            self._apply_threshold_discount(receipt)

    def _apply_product_discount(self, receipt: Receipt) -> None:
        """Apply discount to specific products"""
        if self.discount_percentage is None:
            return

        product_id_set = set(self.product_ids)

        for item in receipt.items:
            if item.product_id in product_id_set:
                item_discount = item.total_price * self.discount_percentage
                item.discount += item_discount
                item.final_price = item.total_price - item.discount

        # Update receipt total discount
        receipt.recalculate_totals()

    def _apply_threshold_discount(self, receipt: Receipt) -> None:
        if (self.threshold_amount is None or
                self.threshold_discount_percentage is None or
                receipt.total_price < self.threshold_amount):
            return

        discount_amount = receipt.total_price * self.threshold_discount_percentage
        current_discount = receipt.discount
        receipt.apply_discount(current_discount + discount_amount)

        receipt_total = receipt.total_price
        if receipt_total > 0:
            for item in receipt.items:
                item_proportion = item.total_price / receipt_total
                item_discount = discount_amount * item_proportion
                item.discount += item_discount
                item.final_price = item.total_price - item.discount
