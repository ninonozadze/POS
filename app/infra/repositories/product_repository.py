from decimal import Decimal
from sqlite3 import Connection
from typing import Callable, List, Optional
from uuid import UUID

from app.domain.models.product import Product

from .base_repository import BaseRepository


class ProductRepository(BaseRepository):
    def __init__(self, connection_factory: Callable[[], Connection]):
        super().__init__(connection_factory, "products")

    def create_table(self) -> None:
        query = """ 
        CREATE TABLE IF NOT EXISTS products (
            id TEXT NOT NULL PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
        """
        with self.get_connection() as conn:
            conn.execute(query)

    def create_product(self, product: Product) -> int | None:
        return self._create(
            (
                "name",
                "price",
                "id",
            ),
            (product.name, float(product.price), str(product.id)),
        )

    def get_product(self, product_uuid: UUID) -> Product | None:
        result = self._read(str(product_uuid))
        if result is None:
            raise ValueError(f"Product with id<{str(product_uuid)}> does not exists.")
        return Product(*result)

    def update_product(self, product_id: UUID, price: Optional[Decimal] = None) -> None:
        updates = {}
        if price is not None:
            updates["price"] = float(price)
        if updates:
            self._update(str(product_id), updates)

    def list(self) -> List[Product]:
        result: List[Product] = []
        rows = self._list_all()
        for row in rows:
            result.append(Product(*row))
        return result