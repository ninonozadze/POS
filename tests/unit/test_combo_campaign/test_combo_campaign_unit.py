import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock
from uuid import uuid4

from app.domain.campaigns.combo_campaign import ComboCampaign
from app.domain.models.receipt import Receipt, ReceiptItem


class TestComboCampaign(unittest.TestCase):

    def setUp(self):
        """Set up initial data for the tests."""
        self.product_ids = [uuid4(), uuid4(), uuid4()]
        self.receipt_id = uuid4()
        self.current_time = datetime.now()
        self.campaign = ComboCampaign(
            name="Combo Deal",
            product_ids=self.product_ids,
            discount_percentage=20,
            start_date=self.current_time,
            end_date=self.current_time + timedelta(days=1)
        )

    def test_initialization_valid(self):
        """Test initialization with valid parameters."""
        self.assertEqual(self.campaign.name, "Combo Deal")
        self.assertEqual(set(self.campaign.product_ids), set(self.product_ids))
        self.assertEqual(self.campaign.discount_percentage, 0.2)

    def test_initialization_invalid_product_ids(self):
        """Test initialization raises ValueError for invalid product_ids."""
        with self.assertRaises(ValueError):
            ComboCampaign(
                name="Invalid Combo Deal",
                product_ids=[uuid4()],
                discount_percentage=20,
                start_date=self.current_time,
                end_date=self.current_time + timedelta(days=1)
            )

    def test_initialization_invalid_discount_percentage(self):
        """Test initialization raises ValueError for invalid discount_percentage."""
        with self.assertRaises(ValueError):
            ComboCampaign(
                name="Invalid Combo Deal",
                product_ids=self.product_ids,
                discount_percentage=0,
                start_date=self.current_time,
                end_date=self.current_time + timedelta(days=1)
            )

        with self.assertRaises(ValueError):
            ComboCampaign(
                name="Invalid Combo Deal",
                product_ids=self.product_ids,
                discount_percentage=101,
                start_date=self.current_time,
                end_date=self.current_time + timedelta(days=1)
            )

    def test_apply_campaign_valid(self):
        """Test applying the campaign when all combo products are present."""
        receipt = Mock(spec=Receipt)
        receipt.id = self.receipt_id
        receipt.total_price = 100
        receipt.discount = 0
        receipt.items = [
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[0],
                 total_price=30,
                 discount=0),
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[1],
                 total_price=30,
                 discount=0),
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[2],
                 total_price=40,
                 discount=0)
        ]

        receipt.apply_discount = Mock()

        self.campaign.apply(receipt)

        receipt.apply_discount.assert_called_once_with(20)

        self.assertEqual(receipt.items[0].discount, 6)
        self.assertEqual(receipt.items[1].discount, 6)
        self.assertEqual(receipt.items[2].discount, 8)

    def test_apply_campaign_missing_products(self):
        """Test applying the campaign when not all combo products are present."""
        receipt = Mock(spec=Receipt)
        receipt.id = self.receipt_id
        receipt.total_price = 60
        receipt.discount = 0
        receipt.items = [
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[0],
                 total_price=30,
                 discount=0),
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[1],
                 total_price=30,
                 discount=0)
        ]

        self.campaign.apply(receipt)

        receipt.apply_discount.assert_not_called()

    def test_apply_campaign_invalid(self):
        """Test applying the campaign when it is expired."""
        expired_campaign = ComboCampaign(
            name="Expired Combo Deal",
            product_ids=self.product_ids,
            discount_percentage=20,
            start_date=self.current_time - timedelta(days=2),
            end_date=self.current_time - timedelta(days=1)  # Expired
        )

        receipt = Mock(spec=Receipt)
        receipt.id = self.receipt_id
        receipt.total_price = 100
        receipt.discount = 0
        receipt.items = [
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[0],
                 total_price=30,
                 discount=0),
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[1],
                 total_price=30,
                 discount=0),
            Mock(spec=ReceiptItem,
                 product_id=self.product_ids[2],
                 total_price=40,
                 discount=0)
        ]

        expired_campaign.apply(receipt)

        receipt.apply_discount.assert_not_called()


if __name__ == "__main__":
    unittest.main()
