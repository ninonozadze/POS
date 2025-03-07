import unittest
from decimal import Decimal
from uuid import uuid4

from fastapi import FastAPI

from app.domain.models.product import Product

app = FastAPI()

class TestProduct(unittest.TestCase):

    def setUp(self) -> None:
        self.product = Product(id=uuid4(), name="Test Product", price=Decimal('10.99'))

    def test_initialization(self) -> None:
        self.assertEqual(self.product.name, "Test Product")
        self.assertEqual(self.product.price, Decimal('10.99'))

    def test_update_price(self) -> None:
        new_price = Decimal('19.99')
        self.product.update_price(new_price)
        self.assertEqual(self.product.price, new_price)

    def test_update_price_to_zero(self) -> None:
        self.product.update_price(Decimal('0.00'))
        # this should not change price
        self.assertEqual(self.product.price, Decimal('10.99'))

    def test_update_price_negative(self) -> None:
        new_price = Decimal('-5.99')
        self.product.update_price(new_price)
        # this should not change price
        self.assertEqual(self.product.price, Decimal('10.99'))

    def test_update_price_same_value(self) -> None:
        original_price = self.product.price
        self.product.update_price(original_price)
        self.assertEqual(self.product.price, original_price)

if __name__ == '__main__':
    unittest.main()
