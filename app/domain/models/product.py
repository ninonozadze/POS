from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID


@dataclass
class Product:
    id: UUID
    name: str
    price: Decimal

    def update_price(self, new_price: Decimal) -> None:
        if new_price < 0:
            return
        self.price = new_price
