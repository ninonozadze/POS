import unittest
from unittest.mock import MagicMock
from uuid import uuid4

from app.domain.campaigns.campaign_manager import CampaignManager
from app.domain.campaigns.campaign_strategy import CampaignStrategy
from app.domain.models.receipt import Receipt
from app.infra.repositories.campaign_repository import CampaignRepository
from app.service.campaign_service import CampaignService


class TestCampaignService(unittest.TestCase):

    def setUp(self):
        self.campaign_repository_mock = MagicMock(CampaignRepository)
        self.manager_mock = MagicMock(CampaignManager)
        self.campaign_service = CampaignService(self.campaign_repository_mock)
        self.campaign_service.manager = self.manager_mock  # Inject the mocked manager

    def test_create_campaign(self):
        campaign_id = uuid4()

        product_id = uuid4()
        required_quantity = 2
        campaign_type = "buy_n_get_n"
        name = "Buy 1 Get 1 Free"

        self.manager_mock.register_campaign.return_value = campaign_id

        campaign = self.campaign_service.create_campaign(
            campaign_type=campaign_type,
            name=name,
            product_id=product_id,
            required_quantity=required_quantity
        )

        self.assertEqual(campaign, campaign_id)
        self.manager_mock.register_campaign.assert_called_once()

    def test_get_campaign(self):
        campaign_id = uuid4()
        campaign_strategy = MagicMock(CampaignStrategy)
        self.manager_mock.get_campaign.return_value = campaign_strategy

        campaign = self.campaign_service.get_campaign(campaign_id)

        self.assertEqual(campaign, campaign_strategy)
        self.manager_mock.get_campaign.assert_called_once_with(campaign_id)

    def test_deactivate_campaign(self):
        campaign_id = uuid4()
        self.manager_mock.deactivate_campaign.return_value = True

        result = self.campaign_service.deactivate_campaign(campaign_id)

        self.assertTrue(result)
        self.manager_mock.deactivate_campaign.assert_called_once_with(campaign_id)

    def test_delete_campaign(self):
        campaign_id = uuid4()
        self.manager_mock.delete_campaign.return_value = True

        result = self.campaign_service.delete_campaign(campaign_id)

        self.assertTrue(result)
        self.manager_mock.delete_campaign.assert_called_once_with(campaign_id)

    def test_apply_campaigns_to_receipt(self):
        receipt = MagicMock(Receipt)
        receipt.is_closed = False
        self.manager_mock.apply_campaigns.return_value = receipt

        updated_receipt = self.campaign_service.apply_campaigns_to_receipt(receipt)

        self.assertEqual(updated_receipt, receipt)
        self.manager_mock.apply_campaigns.assert_called_once_with(receipt)

    def test_create_buy_n_get_n_campaign(self):
        product_id = uuid4()
        required_quantity = 2
        campaign_id = uuid4()
        self.manager_mock.register_campaign.return_value = campaign_id

        campaign = self.campaign_service.create_buy_n_get_n_campaign(
            "Buy 2 Get 1 Free", product_id, required_quantity
        )

        self.assertEqual(campaign, campaign_id)
        self.manager_mock.register_campaign.assert_called_once()

    def test_create_combo_campaign(self):
        product_ids = [uuid4(), uuid4()]
        discount_percentage = 10.0
        campaign_id = uuid4()
        self.manager_mock.register_campaign.return_value = campaign_id

        campaign = self.campaign_service.create_combo_campaign(
            "Combo Deal", product_ids, discount_percentage
        )

        self.assertEqual(campaign, campaign_id)
        self.manager_mock.register_campaign.assert_called_once()

    def test_create_product_discount_campaign(self):
        product_ids = [uuid4(), uuid4()]
        discount_percentage = 15.0
        campaign_id = uuid4()
        self.manager_mock.register_campaign.return_value = campaign_id

        campaign = self.campaign_service.create_product_discount_campaign(
            "Product Discount", product_ids, discount_percentage
        )

        self.assertEqual(campaign, campaign_id)
        self.manager_mock.register_campaign.assert_called_once()

    def test_create_threshold_discount_campaign(self):
        threshold_amount = 100.0
        threshold_discount_percentage = 10.0
        campaign_id = uuid4()
        self.manager_mock.register_campaign.return_value = campaign_id

        campaign = self.campaign_service.create_threshold_discount_campaign(
            "Threshold Discount", threshold_amount, threshold_discount_percentage
        )

        self.assertEqual(campaign, campaign_id)
        self.manager_mock.register_campaign.assert_called_once()


if __name__ == "__main__":
    unittest.main()
