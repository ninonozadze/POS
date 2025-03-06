from typing import Annotated, List, Optional

from pydantic import UUID4, BaseModel, conint

from app.domain.shared.currency import Currency


class CreateReceiptRequest(BaseModel):
    cashier_id: UUID4
    customer_id: Optional[UUID4] = None


class AddItemRequest(BaseModel):
    product_id: UUID4
    quantity: Annotated[int, conint(gt=0)]  # Positive integer


class CloseReceiptRequest(BaseModel):
    currency: Currency = Currency.GEL


class ReceiptItemResponse(BaseModel):
    id: UUID4
    product_id: UUID4
    quantity: int
    total_price: float
    final_price: float


class ReceiptResponse(BaseModel):
    id: UUID4
    cashier_id: UUID4
    shift_id: UUID4
    customer_id: Optional[UUID4] = None
    total_price: float
    final_price: float
    currency: Currency
    is_closed: bool
    items: List[ReceiptItemResponse]