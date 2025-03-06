from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID
from typing import List, Optional

from app.domain.shared.currency import Currency


@dataclass
class ReceiptItem:
    id: UUID
    product_id: UUID
    receipt_id: UUID

    quantity: int
    unit_price: Decimal
    total_price: Decimal
    final_price: Decimal
    discount: Decimal = Decimal("0.00")


@dataclass
class Receipt:
    id: UUID
    customer_id: UUID
    cashier_id: UUID
    items: List[ReceiptItem] = field(default_factory=list)
    total_price: Decimal = Decimal("0.00")
    final_price: Decimal = Decimal("0.00")
    discount: Decimal = Decimal("0.00")
    currency: Currency = Currency.GEL
    is_closed: bool = False

    def apply_discount(self, discount: Decimal) -> None:
        """Applies discount to the entire receipt"""
        self.discount = discount
        self.final_price = self.total_price - discount
