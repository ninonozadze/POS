from dataclasses import dataclass
from uuid import UUID


@dataclass
class Product:
    id: UUID
    name: str
    price: float

    def update_price(self, new_price: float) -> None:
        if new_price < 0:
            return
        self.price = new_price
