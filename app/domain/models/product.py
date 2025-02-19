from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Product:
    id: int
    name: str
    price: Decimal

    def update_price(self, new_price: Decimal) -> None:
        self.price = new_price
