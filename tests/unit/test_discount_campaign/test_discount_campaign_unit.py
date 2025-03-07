import unittest
from unittest.mock import Mock
from datetime import datetime
from uuid import uuid4

from app.domain.campaigns.discount_campaign import DiscountCampaign


class TestDiscountCampaign(unittest.TestCase):

    def setUp(self):
        self.product_ids = [uuid4(), uuid4()]
        self.campaign = DiscountCampaign(
            name="Test Campaign",
            start_date=datetime.now(),
            product_ids=self.product_ids,
            discount_percentage=10,
            threshold_amount=50,
            threshold_discount_percentage=5
        )

    def test_valid_initialization(self):
        """Test valid initialization of DiscountCampaign."""
        self.assertEqual(self.campaign.discount_percentage, 0.1)
        self.assertEqual(self.campaign.threshold_discount_percentage, 0.05)
        self.assertEqual(self.campaign.product_ids, self.product_ids)

    def test_invalid_initialization_no_discount_type(self):
        """Test invalid initialization when no discount type is provided."""
        with self.assertRaises(ValueError):
            DiscountCampaign(
                name="Invalid Campaign",
                start_date=datetime.now()
            )

    def test_invalid_initialization_mismatch_discount(self):
        """Test invalid initialization when product_ids and discount_percentage do not match."""
        with self.assertRaises(ValueError):
            DiscountCampaign(
                name="Invalid Campaign",
                start_date=datetime.now(),
                product_ids=self.product_ids,
                threshold_amount=50,
                threshold_discount_percentage=10
            )

    def test_apply_product_discount(self):
        """Test applying product-specific discount."""
        receipt = Mock()
        receipt.total_price = 100
        receipt.items = [
            Mock(product_id=self.product_ids[0], total_price=30, discount=0, final_price=30),
            Mock(product_id=self.product_ids[1], total_price=20, discount=0, final_price=20),
            Mock(product_id=uuid4(), total_price=50, discount=0, final_price=50)
        ]

        receipt.apply_discount = Mock()

        self.campaign.apply(receipt)

        self.assertEqual(receipt.items[0].discount, 3)
        self.assertEqual(receipt.items[1].discount, 2)
        self.assertEqual(receipt.items[2].discount, 0)

    def test_apply_threshold_discount(self):
        """Test applying threshold-based discount."""
        receipt = Mock()
        receipt.total_price = 40
        receipt.items = []
        receipt.apply_discount = Mock()

        self.campaign.apply(receipt)

        receipt.apply_discount.assert_not_called()


    def test_apply_combined_discount(self):
        """Test applying both product-specific and threshold discounts."""
        receipt = Mock()
        receipt.total_price = 100
        receipt.items = [
            Mock(product_id=self.product_ids[0], total_price=30, discount=0, final_price=30),
            Mock(product_id=self.product_ids[1], total_price=30, discount=0, final_price=30),
            Mock(product_id=uuid4(), total_price=40, discount=0, final_price=40)
        ]
        receipt.apply_discount = Mock()

        self.campaign.apply(receipt)

        self.assertEqual(receipt.items[0].discount, 3)
        self.assertEqual(receipt.items[1].discount, 3)
        self.assertEqual(receipt.items[2].discount, 0)

        self.assertEqual(receipt.apply_discount.call_count, 1)
        receipt.apply_discount.assert_called_once_with(11.0)

    def test_no_discount_applied(self):
        """Test when no discount is applied."""
        receipt = Mock()
        receipt.total_price = 30
        receipt.items = [
            Mock(product_id=uuid4(), total_price=30, discount=0, final_price=30),
            Mock(product_id=uuid4(), total_price=30, discount=0, final_price=30)
        ]
        receipt.apply_discount = Mock()

        self.campaign.apply(receipt)

        receipt.apply_discount.assert_not_called()


if __name__ == '__main__':
    unittest.main()
