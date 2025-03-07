import unittest
from unittest.mock import Mock
from datetime import datetime, timedelta
from uuid import uuid4

from app.domain.models.receipt import Receipt, ReceiptItem
from app.domain.campaigns.buy_n_get_n import BuyNGetNCampaign


class TestBuyNGetNCampaign(unittest.TestCase):

    def setUp(self):
        """Set up initial data for the tests."""
        self.product_id = uuid4()
        self.receipt_id = uuid4()
        self.current_time = datetime.now()
        self.campaign = BuyNGetNCampaign(
            name="Buy 2 Get 1 Free",
            product_id=self.product_id,
            required_quantity=2,
            start_date=self.current_time,
            end_date=self.current_time + timedelta(days=1)
        )

    def test_initialization_valid(self):
        """Test initialization with valid parameters."""
        self.assertEqual(self.campaign.name, "Buy 2 Get 1 Free")
        self.assertEqual(self.campaign.product_id, self.product_id)
        self.assertEqual(self.campaign.required_quantity, 2)

    def test_initialization_invalid_required_quantity(self):
        """Test initialization raises ValueError for invalid required_quantity."""
        with self.assertRaises(ValueError):
            BuyNGetNCampaign(
                name="Buy 0 Get 1 Free",
                product_id=self.product_id,
                required_quantity=0,
                start_date=self.current_time,
                end_date=self.current_time + timedelta(days=1)
            )

    def test_apply_campaign_valid(self):
        """Test applying the campaign to a receipt where the condition is met."""
        receipt = Mock(spec=Receipt)
        receipt.id = self.receipt_id
        item = Mock(spec=ReceiptItem)
        item.product_id = self.product_id
        item.quantity = 2
        receipt.items = [item]

        free_item = Mock(spec=ReceiptItem)
        free_item.id = uuid4()
        receipt.add_item = Mock()

        ReceiptItem.create = Mock(return_value=free_item)

        self.campaign.apply(receipt)

        receipt.add_item.assert_called_once_with(free_item)

    def test_apply_campaign_not_met_condition(self):
        """Test applying the campaign when the condition is not met."""
        receipt = Mock(spec=Receipt)
        receipt.id = self.receipt_id
        item = Mock(spec=ReceiptItem)
        item.product_id = self.product_id
        item.quantity = 1
        receipt.items = [item]

        self.campaign.apply(receipt)

        receipt.add_item.assert_not_called()

    def test_apply_campaign_invalid(self):
        """Test applying the campaign when it is expired."""
        expired_campaign = BuyNGetNCampaign(
            name="Buy 2 Get 1 Free",
            product_id=self.product_id,
            required_quantity=2,
            start_date=self.current_time - timedelta(days=2),
            end_date=self.current_time - timedelta(days=1)  # Expired
        )

        receipt = Mock(spec=Receipt)
        receipt.id = self.receipt_id
        item = Mock(spec=ReceiptItem)
        item.product_id = self.product_id
        item.quantity = 2
        receipt.items = [item]

        expired_campaign.apply(receipt)

        receipt.add_item.assert_not_called()


if __name__ == "__main__":
    unittest.main()
