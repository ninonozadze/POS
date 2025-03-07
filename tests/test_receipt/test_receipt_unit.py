import unittest
from uuid import uuid4

from app.domain.shared.currency import Currency
from app.domain.models.receipt import ReceiptItem, Receipt


class TestReceipt(unittest.TestCase):

    def setUp(self) -> None:
        self.cashier_id = uuid4()
        self.shift_id = uuid4()
        self.customer_id = uuid4()
        self.receipt = Receipt.create(self.cashier_id, self.shift_id, self.customer_id)

    def test_create_receipt(self) -> None:
        self.assertEqual(self.receipt.cashier_id, self.cashier_id)
        self.assertEqual(self.receipt.shift_id, self.shift_id)
        self.assertEqual(self.receipt.customer_id, self.customer_id)
        self.assertEqual(self.receipt.items, [])
        self.assertEqual(self.receipt.total_price, 0.0)
        self.assertEqual(self.receipt.final_price, 0.0)
        self.assertEqual(self.receipt.currency, Currency.GEL)
        self.assertFalse(self.receipt.is_closed)

    def test_add_item_to_receipt(self) -> None:
        item = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=2,
            unit_price=10.0
        )
        self.receipt.add_item(item)

        self.assertEqual(len(self.receipt.items), 1)
        self.assertEqual(self.receipt.total_price, 20.0)
        self.assertEqual(self.receipt.final_price, 20.0)

    def test_add_item_to_closed_receipt(self) -> None:
        self.receipt.close()
        item = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=2,
            unit_price=10.0
        )

        with self.assertRaises(ValueError):
            self.receipt.add_item(item)

    def test_recalculate_totals(self) -> None:
        item1 = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=2,
            unit_price=10.0
        )
        item2 = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=3,
            unit_price=5.0
        )
        self.receipt.add_item(item1)
        self.receipt.add_item(item2)

        self.assertEqual(self.receipt.total_price, 35.0)
        self.assertEqual(self.receipt.final_price, 35.0)

    def test_apply_discount(self) -> None:
        item = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=2,
            unit_price=10.0
        )
        self.receipt.add_item(item)

        self.receipt.apply_discount(5.0)

        self.assertEqual(self.receipt.discount, 5.0)
        self.assertEqual(self.receipt.final_price, 15.0)

    def test_apply_negative_discount(self) -> None:
        item = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=2,
            unit_price=10.0
        )
        self.receipt.add_item(item)

        with self.assertRaises(ValueError):
            self.receipt.apply_discount(-5.0)

    def test_final_price_after_discount_cannot_be_negative(self) -> None:
        item = ReceiptItem.create(
            receipt_id=self.receipt.id,
            product_id=uuid4(),
            quantity=2,
            unit_price=10.0
        )
        self.receipt.add_item(item)

        with self.assertRaises(ValueError):
            self.receipt.apply_discount(30.0)

    def test_close_receipt(self) -> None:
        self.receipt.close()
        self.assertTrue(self.receipt.is_closed)


if __name__ == "__main__":
    unittest.main()
