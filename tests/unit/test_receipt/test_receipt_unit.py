import unittest
from unittest.mock import Mock
from uuid import uuid4

from app.domain.models.receipt import Receipt, ReceiptItem
from app.domain.shared.currency import Currency


class TestReceipt(unittest.TestCase):
    def setUp(self):
        self.cashier_id = uuid4()
        self.shift_id = uuid4()
        self.customer_id = uuid4()

    def _create_mock_receipt_item(self,
                                  total_price=20.0,
                                  final_price=20.0,
                                  product_id=None,
                                  quantity=2,
                                  unit_price=10.0,
                                  discount=0.0):
        """Helper method to create a mock ReceiptItem with specified attributes"""
        mock_item = Mock(spec=ReceiptItem)
        mock_item.total_price = total_price
        mock_item.final_price = final_price
        mock_item.product_id = product_id or uuid4()
        mock_item.quantity = quantity
        mock_item.unit_price = unit_price
        mock_item.discount = discount
        mock_item.receipt_id = self.shift_id
        return mock_item

    def test_receipt_creation(self):
        """Test basic receipt creation"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id,
            customer_id=self.customer_id
        )

        self.assertIsNotNone(receipt.id)
        self.assertEqual(receipt.cashier_id, self.cashier_id)
        self.assertEqual(receipt.shift_id, self.shift_id)
        self.assertEqual(receipt.customer_id, self.customer_id)
        self.assertFalse(receipt.is_closed)
        self.assertEqual(receipt.total_price, 0.0)
        self.assertEqual(receipt.final_price, 0.0)
        self.assertEqual(receipt.currency, Currency.GEL)

    def test_add_item_to_closed_receipt_raises_error(self):
        """Test that adding an item to a closed receipt raises an error"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )
        receipt.close()

        item = ReceiptItem.create(
            receipt_id=receipt.id,
            product_id=uuid4(),
            quantity=1,
            unit_price=10.0
        )

        with self.assertRaises(ValueError):
            receipt.add_item(item)

    def test_recalculate_totals_with_mocks(self):
        """Test recalculation of totals with multiple mocked items"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        mock_item1 = self._create_mock_receipt_item(
            total_price=20.0,
            final_price=20.0
        )

        mock_item2 = self._create_mock_receipt_item(
            total_price=15.0,
            final_price=13.0,
            discount=2.0
        )

        receipt.items = [mock_item1, mock_item2]
        receipt.recalculate_totals()

        self.assertEqual(receipt.total_price, 35.0)
        self.assertEqual(receipt.final_price, 33.0)

    def test_pay_receipt(self):
        """Test paying a receipt with mocked total price"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        mock_item = self._create_mock_receipt_item(
            total_price=20.0,
            final_price=20.0
        )
        receipt.items = [mock_item]
        receipt.recalculate_totals()

        transaction_id = uuid4()
        receipt.pay(amount=20.0, transaction_id=transaction_id)

        self.assertEqual(receipt.amount_paid, 20.0)
        self.assertTrue(receipt.is_closed)
        self.assertIn(transaction_id, receipt.transactions)

    def test_pay_negative_amount_raises_error(self):
        """Test that paying a negative amount raises an error"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        with self.assertRaises(ValueError):
            receipt.pay(amount=-10.0, transaction_id=uuid4())

    def test_apply_discount(self):
        """Test applying a discount to a receipt with mocked total price"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        mock_item = self._create_mock_receipt_item(
            total_price=20.0,
            final_price=20.0
        )
        receipt.items = [mock_item]
        receipt.recalculate_totals()

        receipt.apply_discount(5.0)

        self.assertEqual(receipt.discount, 5.0)
        self.assertEqual(receipt.final_price, 15.0)

    def test_apply_negative_discount_raises_error(self):
        """Test that applying a negative discount raises an error"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        with self.assertRaises(ValueError):
            receipt.apply_discount(-5.0)

    def test_apply_discount_exceeding_total_price_raises_error(self):
        """Test that applying a discount larger than total price raises an error"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        mock_item = self._create_mock_receipt_item(
            total_price=20.0,
            final_price=20.0
        )
        receipt.items = [mock_item]
        receipt.recalculate_totals()

        with self.assertRaises(ValueError):
            receipt.apply_discount(25.0)

    def test_close_receipt(self):
        """Test closing a receipt"""
        receipt = Receipt.create(
            cashier_id=self.cashier_id,
            shift_id=self.shift_id
        )

        receipt.close()

        self.assertTrue(receipt.is_closed)


if __name__ == '__main__':
    unittest.main()