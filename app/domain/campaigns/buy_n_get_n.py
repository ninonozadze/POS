from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt, ReceiptItem


class BuyNGetNCampaign(CampaignStrategy):
    """Buy N items and get 1 for free"""

    def __init__(self,
                 name: str,
                 product_id: UUID,
                 required_quantity: int,
                 start_date: datetime = datetime.now(),
                 end_date: Optional[datetime] = None):
        super().__init__(name, start_date, end_date)
        self.product_id = product_id
        self.required_quantity = required_quantity

        # Validate parameters
        if required_quantity <= 0:
            raise ValueError("Required quantity must be positive")

    def apply(self, receipt: Receipt) -> None:
        """Apply buy N get 1 free discount to receipt"""
        if not self.is_valid():
            return

        for item in receipt.items:
            if (item.product_id == self.product_id and
                    item.quantity >= self.required_quantity):
                free_item = ReceiptItem.create(
                    receipt_id=receipt.id,
                    product_id=self.product_id,
                    quantity=1,
                    unit_price=Decimal("0.00")
                )
                receipt.add_item(free_item)

                break