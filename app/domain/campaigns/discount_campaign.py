from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt


class DiscountCampaign(CampaignStrategy):
    """
    Applies discounts in two possible ways:
    1. Product-specific: When receipt contains specific products
    2. Threshold-based: When total receipt amount exceeds a certain value
    """

    def __init__(
            self,
            name: str,
            start_date: datetime,
            end_date: Optional[datetime] = None,
            product_ids: Optional[List[UUID]] = None,
            discount_percentage: Optional[Decimal] = None,
            threshold_amount: Optional[Decimal] = None,
            threshold_discount_percentage: Optional[Decimal] = None
    ):
        super().__init__(name, start_date, end_date)

        # Product-specific discount properties
        self.product_ids = product_ids or []
        self.discount_percentage = None
        if discount_percentage is not None:
            self.discount_percentage = discount_percentage / Decimal("100")

        # Threshold-based discount properties
        self.threshold_amount = threshold_amount
        self.threshold_discount_percentage = None
        if threshold_discount_percentage is not None:
            self.threshold_discount_percentage = (
                    threshold_discount_percentage / Decimal("100")
            )

        # Validate that at least one discount type is configured
        if (not self.product_ids and self.discount_percentage is None and
                self.threshold_amount is None and
                self.threshold_discount_percentage is None):
            raise ValueError("At least one discount type must be configured")

        # Validate product discount configuration
        if (bool(self.product_ids) != bool(self.discount_percentage)):
            raise ValueError("Both product_ids and discount_percentage "
                             "must be provided for product discounts")

        # Validate threshold discount configuration
        if (bool(self.threshold_amount) != bool(self.threshold_discount_percentage)):
            raise ValueError(
                "Both threshold_amount and threshold_discount_percentage "
                "must be provided for threshold discounts")

    def apply(self, receipt: Receipt) -> None:
        """Apply both product-specific and threshold-based discounts to the receipt"""

        # apply product-specific discounts
        product_discount = self._apply_product_discounts(receipt)
        # apply threshold-based discount if applicable
        threshold_discount = self._apply_threshold_discount(receipt)
        # apply the total discount to the receipt
        total_discount = product_discount + threshold_discount
        if total_discount > Decimal("0"):
            receipt.apply_discount(total_discount)

    def _apply_product_discounts(self, receipt: Receipt) -> Decimal:
        """Apply discounts to specific products in the receipt"""
        if not self.product_ids or self.discount_percentage is None:
            return Decimal("0")

        total_discount = Decimal("0")
        for item in receipt.items:
            if item.product_id in self.product_ids:
                item_discount = item.total_price * self.discount_percentage
                item.discount += item_discount
                item.final_price -= item_discount
                total_discount += item_discount

        return total_discount

    def _apply_threshold_discount(self, receipt: Receipt) -> Decimal:
        """Apply discount if total receipt amount exceeds the threshold"""
        if (self.threshold_amount is None or
                self.threshold_discount_percentage is None or
                receipt.total_price < self.threshold_amount):
            return Decimal("0")

        threshold_discount = receipt.total_price * self.threshold_discount_percentage

        return threshold_discount