import unittest
from unittest.mock import MagicMock
from uuid import uuid4

from app.domain.models.product import Product
from app.infra.repositories.product_repository import ProductRepository
from app.service.product_service import ProductService


class TestProductService(unittest.TestCase):
    def setUp(self):
        self.product_repo_mock = MagicMock(ProductRepository)
        self.product_service = ProductService(self.product_repo_mock)

    def test_add_product(self):
        name = "Test Product"
        price = 10.0
        product_id = uuid4()
        product = Product(id=product_id, name=name, price=price)
        self.product_repo_mock.create_product.return_value = product

        result = self.product_service.add_product(name, price)

        self.assertEqual(result.name, name)
        self.assertEqual(result.price, price)
        self.product_repo_mock.create_product.assert_called_once()

    def test_add_product_with_negative_price(self):
        name = "Test Product"
        price = -10.0

        with self.assertRaises(ValueError):
            self.product_service.add_product(name, price)

    def test_get_product(self):
        product_id = uuid4()
        product = Product(id=product_id, name="Test Product", price=10.0)
        self.product_repo_mock.get_product.return_value = product

        result = self.product_service.get_product(product_id)

        self.assertEqual(result.id, product_id)
        self.product_repo_mock.get_product.assert_called_once_with(product_id)

    def test_get_product_not_found(self):
        product_id = uuid4()
        self.product_repo_mock.get_product.side_effect = ValueError

        result = self.product_service.get_product(product_id)

        self.assertIsNone(result)
        self.product_repo_mock.get_product.assert_called_once_with(product_id)

    def test_update_price(self):
        product_id = uuid4()
        price = 20.0
        product = Product(id=product_id, name="Test Product", price=10.0)
        self.product_repo_mock.get_product.return_value = product

        result = self.product_service.update_price(product_id, price)

        self.assertEqual(result.price, price)
        self.product_repo_mock.update_product.assert_called_once_with(product_id, price)

    def test_update_price_not_found(self):
        product_id = uuid4()
        price = 20.0
        self.product_repo_mock.get_product.return_value = None

        with self.assertRaises(ValueError):
            self.product_service.update_price(product_id, price)

    def test_list_products(self):
        product = Product(id=uuid4(), name="Test Product", price=10.0)
        self.product_repo_mock.list.return_value = [product]

        result = self.product_service.list_products()

        self.assertEqual(len(result), 1)
        self.product_repo_mock.list.assert_called_once()

if __name__ == "__main__":
    unittest.main()
