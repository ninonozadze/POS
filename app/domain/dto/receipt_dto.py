from typing import Annotated, Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, confloat, conint, validator

from app.domain.shared.currency import Currency


class CreateReceiptRequest(BaseModel):
    cashier_id: UUID
    customer_id: Optional[UUID] = None


class AddItemRequest(BaseModel):
    product_id: UUID
    quantity: Annotated[int, conint(gt=0)] = Field(...,
                                                   description="Quantity must be "
                                                               "greater than zero")

    @validator('quantity')
    def quantity_must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError('Quantity must be greater than zero')
        return v


class CloseReceiptRequest(BaseModel):
    currency: Currency = Currency.GEL


class DiscountRequest(BaseModel):
    amount: Annotated[float, confloat(ge=0)] = Field(...,
                                                     description="Discount amount "
                                                                 "must be non-negative")

    @validator('amount')
    def amount_must_be_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError('Discount amount cannot be negative')
        return v


class PaymentRequest(BaseModel):
    receipt_id: UUID
    amount: Annotated[float, confloat(gt=0)] = Field(...,
                                                     description="Payment amount must "
                                                                 "be greater than zero")
    currency: Currency

    @validator('amount')
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError('Payment amount must be greater than zero')
        return v

    @validator('currency')
    def currency_must_be_valid(cls, v: Currency) -> Currency:
        if v.name not in Currency.__members__:
            raise ValueError('Invalid currency')
        return v


class PaymentResponse(BaseModel):
    receipt_id: UUID
    status: str
    message: str


class ReceiptItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    quantity: int
    unit_price: float
    total_price: float
    final_price: float
    discount: float = 0.0

    @classmethod
    def model_validate(cls, obj: Any, *, strict: Optional[bool] = None,
                       from_attributes: Optional[bool] = None,
                       context: Optional[Any] = None) -> "ReceiptItemResponse":

        if isinstance(obj, dict):
            return super().model_validate(obj, strict=strict,
                                          from_attributes=from_attributes,
                                          context=context)

        return cls(
            id=obj.id,
            product_id=obj.product_id,
            quantity=obj.quantity,
            unit_price=obj.unit_price,
            total_price=obj.total_price,
            final_price=obj.final_price,
            discount=getattr(obj, 'discount', 0.0)
        )


class ReceiptResponse(BaseModel):
    id: UUID
    cashier_id: UUID
    shift_id: UUID
    customer_id: Optional[UUID] = None
    total_price: float
    final_price: float
    currency: Currency
    is_closed: bool
    discount: float = 0.0
    items: List[ReceiptItemResponse]

    @classmethod
    def model_validate(cls, obj: Any, *, strict: Optional[bool] = None,
                       from_attributes: Optional[bool] = None,
                       context: Optional[Any] = None) -> "ReceiptResponse":

        if isinstance(obj, dict):
            if "items" in obj and obj["items"]:
                obj["items"] = [ReceiptItemResponse.model_validate(item) for item in
                                obj["items"]]
            return super().model_validate(obj, strict=strict,
                                          from_attributes=from_attributes,
                                          context=context)

        return cls(
            id=obj.id,
            cashier_id=obj.cashier_id,
            shift_id=obj.shift_id,
            customer_id=obj.customer_id,
            total_price=obj.total_price,
            final_price=obj.final_price,
            currency=obj.currency,
            is_closed=obj.is_closed,
            discount=getattr(obj, 'discount', 0.0),
            items=[ReceiptItemResponse.model_validate(item) for item in obj.items]
        )


class GetReceiptResponse(BaseModel):
    receipt: ReceiptResponse
    discounted_amount: float

    @classmethod
    def model_validate(cls, obj: Any, *, strict: Optional[bool] = None,
                       from_attributes: Optional[bool] = None,
                       context: Optional[Any] = None) -> "GetReceiptResponse":

        if isinstance(obj, dict):
            if "receipt" in obj and obj["receipt"]:
                obj["receipt"] = ReceiptResponse.model_validate(obj["receipt"])
            return super().model_validate(obj, strict=strict,
                                          from_attributes=from_attributes,
                                          context=context)

        return cls(
            receipt=ReceiptResponse.model_validate(obj.receipt),
            discounted_amount=obj.discounted_amount
        )


class GetReceiptQuotesResponse(BaseModel):
    quotes: Dict[Currency, float]

    @classmethod
    def model_validate(cls, obj: Any, *, strict: Optional[bool] = None,
                       from_attributes: Optional[bool] = None,
                       context: Optional[Any] = None) -> "GetReceiptQuotesResponse":

        if isinstance(obj, dict):
            return super().model_validate(obj, strict=strict,
                                          from_attributes=from_attributes,
                                          context=context)

        return cls(quotes=obj.quotes)
