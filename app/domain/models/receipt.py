from dataclasses import dataclass, field
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4


from app.domain.shared.currency import Currency


@dataclass
class ReceiptItem:
    id: UUID
    product_id: UUID
    receipt_id: UUID

    quantity: int
    unit_price: Decimal  # Price per unit
    total_price: Decimal  # price * quantity
    final_price: Decimal  # Price after discounts
    discount: Decimal = Decimal("0.00")

    @classmethod
    def create(cls,
               receipt_id: UUID,
               product_id: UUID,
               quantity: int,
               unit_price: Decimal) -> "ReceiptItem":
        total = unit_price * Decimal(quantity)
        return cls(
            id=uuid4(),
            receipt_id=receipt_id,
            product_id=product_id,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total,
            final_price=total
        )


@dataclass
class Receipt:
    id: UUID
    cashier_id: UUID
    shift_id: UUID
    customer_id: Optional[UUID] = None
    total_price: Decimal = Decimal("0.00")
    final_price: Decimal = Decimal("0.00")
    currency: Currency = Currency.GEL
    is_closed: bool = False
    items: List[ReceiptItem] = field(default_factory=list)
    discount: Decimal = Decimal("0.00")

    @classmethod
    def create(cls,
               cashier_id: UUID,
               shift_id: UUID,
               customer_id: Optional[UUID] = None) \
            -> "Receipt":
        return cls(
            id=uuid4(),
            cashier_id=cashier_id,
            shift_id=shift_id,
            customer_id=customer_id
        )

    def add_item(self, item: ReceiptItem) -> None:
        if self.is_closed:
            raise ValueError("Cannot add items to a closed receipt")

        self.items.append(item)
        self.recalculate_totals()

    def recalculate_totals(self) -> None:
        self.total_price = sum(
            (item.total_price for item in self.items),
            Decimal("0.00")
        )
        self.final_price = sum(
            (item.final_price for item in self.items),
            Decimal("0.00")
        )

    def close(self) -> None:
        self.is_closed = True

    def apply_discount(self, discount: Decimal) -> None:
        """Applies discount to the entire receipt"""
        self.discount = discount
        self.final_price = self.total_price - discount
