from typing import Annotated, List, Optional

from pydantic import UUID4, BaseModel, conint

from app.domain.shared.currency import Currency


class CreateReceiptRequest(BaseModel):
    cashier_id: UUID4
    customer_id: Optional[UUID4] = None


class AddItemRequest(BaseModel):
    product_id: UUID4
    quantity: Annotated[int, conint(gt=0)]

class CloseReceiptRequest(BaseModel):
    currency: Currency = Currency.GEL


class ApplyDiscountRequest(BaseModel):
    amount: float


class UpdateItemQuantityRequest(BaseModel):
    quantity: Annotated[int, conint(gt=0)]


class ReceiptItemResponse(BaseModel):
    id: UUID4
    product_id: UUID4
    quantity: int
    unit_price: float
    total_price: float
    final_price: float
    discount: float = 0.0


class ReceiptResponse(BaseModel):
    id: UUID4
    cashier_id: UUID4
    shift_id: UUID4
    customer_id: Optional[UUID4] = None
    total_price: float
    final_price: float
    currency: Currency
    is_closed: bool
    discount: float = 0.0
    items: List[ReceiptItemResponse]


class ReceiptSummaryResponse(BaseModel):
    id: UUID4
    total_price: float
    final_price: float
    currency: Currency
    is_closed: bool
    discount: float = 0.0
    item_count: int


class CustomerReceiptResponse(BaseModel):
    id: UUID4
    total_price: float
    final_price: float
    currency: Currency
    discount: float = 0.0
    items: List[ReceiptItemResponse]
    saved_amount: float