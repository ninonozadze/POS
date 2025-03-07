from pydantic import BaseModel


class CreateProductRequest(BaseModel):
    name: str
    price: float


from typing import Any, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


# Response models
class ProductResponse(BaseModel):
    id: UUID
    name: str
    price: float

    @classmethod
    def model_validate(cls, obj: Any, *, strict: Optional[bool] = None,
                       from_attributes: Optional[bool] = None,
                       context: Optional[Any] = None) -> "ProductResponse":

        if isinstance(obj, dict):
            return super().model_validate(obj, strict=strict,
                                          from_attributes=from_attributes,
                                          context=context)

        return cls(
            id=obj.id,
            name=obj.name,
            price=obj.price
        )


class ProductsListResponse(BaseModel):
    products: List[ProductResponse]


class UpdatePriceRequest(BaseModel):
    price: float = Field(..., gt=0, description="New product price (must be positive)")

    @validator('price')
    def price_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError('Price must be positive')
        return v
