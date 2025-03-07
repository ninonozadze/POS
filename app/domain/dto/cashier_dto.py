from typing import Annotated, List

from pydantic import UUID4, BaseModel, Field, confloat, conint, validator

from app.domain.dto.receipt_dto import (
    ReceiptResponse,
)


# Request Models
class ItemDiscountRequest(BaseModel):
    product_id: UUID4
    discount_percentage: Annotated[float, confloat(ge=0, le=100)] = Field(
        0.0, description="Discount percentage (0-100)"
    )

    @validator('discount_percentage')
    def validate_discount_percentage(cls, v: float) -> float:
        if v < 0 or v > 100:
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class ThresholdDiscountRequest(BaseModel):
    threshold_amount: Annotated[float, confloat(gt=0)] = Field(
        0.1, description="Minimum purchase amount to qualify for discount"
    )
    discount_percentage: Annotated[float, confloat(ge=0, le=100)] = Field(
        0.0, description="Discount percentage (0-100)"
    )

    @validator('threshold_amount')
    def validate_threshold_amount(cls, v: float) -> float:
        if v <= 0:
            raise ValueError('Threshold amount must be positive')
        return v

    @validator('discount_percentage')
    def validate_discount_percentage(cls, v: float) -> float:
        if v < 0 or v > 100:
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class BuyNGetNRequest(BaseModel):
    product_id: UUID4
    buy_quantity: Annotated[int, conint(gt=0)] = Field(
        1, description="Number of items customer must buy"
    )
    get_quantity: Annotated[int, conint(gt=0)] = Field(
        1, description="Number of free items customer receives"
    )

    @validator('buy_quantity', 'get_quantity')
    def validate_quantities(cls, v: int) -> int:
        if v <= 0:
            raise ValueError('Quantity must be positive')
        return v


class ComboDiscountRequest(BaseModel):
    product_ids: List[UUID4] = Field(
        default_factory=list, description="Products that form the combo (minimum 2)"
    )
    discount_percentage: Annotated[float, confloat(ge=0, le=100)] = Field(
        0.0, description="Discount percentage when all products are purchased together"
    )

    @validator('product_ids')
    def validate_product_ids(cls, v: List[UUID4]) -> List[UUID4]:
        if len(v) < 2:
            raise ValueError('Combo must include at least two products')
        return v

    @validator('discount_percentage')
    def validate_discount_percentage(cls, v: float) -> float:
        if v < 0 or v > 100:
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class UpdateItemQuantityRequest(BaseModel):
    quantity: Annotated[int, conint(gt=0)] = Field(
        1, description="New quantity (must be positive)"
    )

    @validator('quantity')
    def validate_quantity(cls, v: int) -> int:
        if v <= 0:
            raise ValueError('Quantity must be positive')
        return v


# Response Models
class ShiftReceiptsResponse(BaseModel):
    shift_id: UUID4
    receipts: List[ReceiptResponse]
