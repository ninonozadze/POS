from dataclasses import dataclass
from uuid import UUID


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
