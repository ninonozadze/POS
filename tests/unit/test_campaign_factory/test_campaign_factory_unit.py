import pytest

from app.domain.campaigns.buy_n_get_n import BuyNGetNCampaign
from app.domain.campaigns.campaign_factory import CampaignFactory
from app.domain.campaigns.combo_campaign import ComboCampaign
from app.domain.campaigns.discount_campaign import DiscountCampaign


def test_create_buy_n_get_n_campaign():
    campaign = CampaignFactory.create_campaign(
        campaign_type="buy_n_get_n",
        name="Buy 2 Get 1 Free",
        product_id=123,
        required_quantity=2
    )

    assert isinstance(campaign, BuyNGetNCampaign)
    assert campaign.name == "Buy 2 Get 1 Free"
    assert campaign.product_id == 123
    assert campaign.required_quantity == 2


def test_create_combo_campaign():
    campaign = CampaignFactory.create_campaign(
        campaign_type="combo",
        name="Combo Discount",
        product_ids=[1, 2, 3],
        discount_percentage=20
    )

    assert isinstance(campaign, ComboCampaign)
    assert campaign.name == "Combo Discount"
    assert campaign.product_ids == [1, 2, 3]
    assert campaign.discount_percentage == 0.2


def test_create_discount_campaign_with_product_ids():
    campaign = CampaignFactory.create_campaign(
        campaign_type="discount",
        name="Product Discount",
        product_ids=[10, 20],
        discount_percentage=15
    )

    assert isinstance(campaign, DiscountCampaign)
    assert campaign.name == "Product Discount"
    assert campaign.product_ids == [10, 20]
    assert campaign.discount_percentage == 0.15


def test_create_discount_campaign_with_threshold():
    campaign = CampaignFactory.create_campaign(
        campaign_type="discount",
        name="Threshold Discount",
        threshold_amount=100,
        threshold_discount_percentage=10
    )

    assert isinstance(campaign, DiscountCampaign)
    assert campaign.name == "Threshold Discount"
    assert campaign.threshold_amount == 100
    assert campaign.threshold_discount_percentage == 0.1


def test_create_discount_campaign_missing_discount_percentage():
    with pytest.raises(ValueError,
                       match="discount_percentage is required "
                             "when product_ids is provided"):
        CampaignFactory.create_campaign(
            campaign_type="discount",
            name="Invalid Discount",
            product_ids=[5, 6]
        )


def test_create_discount_campaign_missing_threshold_discount():
    with pytest.raises(ValueError,
                       match="threshold_discount_percentage is required "
                             "when threshold_amount is provided"):
        CampaignFactory.create_campaign(
            campaign_type="discount",
            name="Invalid Threshold Discount",
            threshold_amount=200
        )


def test_create_unknown_campaign_type():
    with pytest.raises(ValueError,
                       match="Unknown campaign type: invalid_type"):
        CampaignFactory.create_campaign(
            campaign_type="invalid_type",
            name="Invalid Campaign"
        )

