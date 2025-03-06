from decimal import Decimal

from pydantic import BaseModel


class CreateProductRequest(BaseModel):
    name: str
    price: Decimal
