from dataclasses import dataclass
from uuid import UUID

from app.domain.models.currency import Currency


@dataclass
class ReceiptItem:
    id: UUID
    product_id: UUID
    receipt_id: UUID

    quantity: int
    unit_price: float
    total_price: float
    final_price: float

    #maybee add discounts later

@dataclass
class Receipt:
    id: UUID
    customer_id: UUID
    cachier_id: UUID

    items: list[ReceiptItem]
    total_price: float
    final_price: float

    currency: Currency = Currency.GEL
    is_closed: bool = False