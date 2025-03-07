from typing import List, Optional
from uuid import UUID, uuid4

from app.domain.models.product import Product
from app.infra.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo

    def add_product(self, name: str, price: float) -> Product:
        if price < 0:
            raise ValueError("Product with negative price not allowed")
        product = Product(id=uuid4(), name=name, price=price)
        self.product_repo.create_product(product)
        return product

    def get_product(self, product_id: UUID) -> Optional[Product]:
        try:
            return self.product_repo.get_product(product_id)
        except ValueError:
            return None

    def update_price(self, product_id: UUID, price: float) -> Optional[Product]:
        product = self.get_product(product_id)
        if not product:
            raise ValueError(f"Product with id<{product_id}> does not exist.")

        product.update_price(price)
        self.product_repo.update_product(product.id, price)
        product = self.get_product(product_id)
        return product

    def list_products(self) -> List[Product]:
        return self.product_repo.list()