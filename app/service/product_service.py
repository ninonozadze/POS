import sqlite3
from typing import List
from uuid import UUID, uuid4

from app.domain.models.product import Product
from app.infra.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    def add_product(self, name: str, price: float) -> Product:
        product = Product(name=name, price=price, id=uuid4())

        res = self.product_repository.create_product(product)
        if res is not None:
            return product

        raise sqlite3.DatabaseError(
            "Error occurred while adding product to the database"
        )

    def list_products(self) -> List[Product]:
        return self.product_repository.list()

    def update_price(self, product_uuid: UUID, new_price: float) -> Product:
        product = self.get_product(product_uuid)
        if product is None:
            raise ValueError(f"Product with id<{product_uuid}> does not exist.")
        self.product_repository.update_product(product_uuid, price=new_price)
        return product

    def get_product(self, product_uuid: UUID) -> Product | None:
        try:
            product = self.product_repository.get_product(product_uuid)
            return product
        except ValueError:
            return None
