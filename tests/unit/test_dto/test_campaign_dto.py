from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.domain.dto.campaign_dto import (
    BuyNGetNCampaignRequest,
    CampaignResponse,
    ComboCampaignRequest,
    ProductDiscountCampaignRequest,
    ThresholdDiscountCampaignRequest,
)


def generate_uuid():
    return uuid4()

def test_buy_n_get_n_campaign_request_valid():
    data = {
        "name": "Buy 1 Get 1 Free",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_id": generate_uuid(),
        "required_quantity": 2
    }
    campaign = BuyNGetNCampaignRequest(**data)
    assert campaign.name == "Buy 1 Get 1 Free"
    assert campaign.required_quantity == 2

def test_buy_n_get_n_campaign_request_invalid_required_quantity():
    data = {
        "name": "Buy 1 Get 1 Free",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_id": generate_uuid(),
        "required_quantity": -1
    }
    with pytest.raises(ValidationError):
        BuyNGetNCampaignRequest(**data)


def test_combo_campaign_request_valid():
    data = {
        "name": "Combo Deal",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid(), generate_uuid()],
        "discount_percentage": 10.0
    }
    campaign = ComboCampaignRequest(**data)
    assert campaign.name == "Combo Deal"
    assert len(campaign.product_ids) == 2
    assert campaign.discount_percentage == 10.0

def test_combo_campaign_request_invalid_product_ids():
    data = {
        "name": "Combo Deal",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid()],
        "discount_percentage": 10.0
    }
    with pytest.raises(ValidationError):
        ComboCampaignRequest(**data)

def test_combo_campaign_request_invalid_discount_percentage():
    data = {
        "name": "Combo Deal",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid(), generate_uuid()],
        "discount_percentage": 110.0
    }
    with pytest.raises(ValidationError):
        ComboCampaignRequest(**data)


def test_product_discount_campaign_request_valid():
    data = {
        "name": "Product Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid()],
        "discount_percentage": 15.0
    }
    campaign = ProductDiscountCampaignRequest(**data)
    assert campaign.name == "Product Discount"
    assert len(campaign.product_ids) == 1
    assert campaign.discount_percentage == 15.0

def test_product_discount_campaign_request_invalid_product_ids():
    data = {
        "name": "Product Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [],  # Empty list
        "discount_percentage": 15.0
    }
    with pytest.raises(ValidationError):
        ProductDiscountCampaignRequest(**data)

def test_product_discount_campaign_request_invalid_discount_percentage():
    data = {
        "name": "Product Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid()],
        "discount_percentage": 105.0
    }
    with pytest.raises(ValidationError):
        ProductDiscountCampaignRequest(**data)


def test_threshold_discount_campaign_request_valid():
    data = {
        "name": "Threshold Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "threshold_amount": 100.0,
        "threshold_discount_percentage": 10.0
    }
    campaign = ThresholdDiscountCampaignRequest(**data)
    assert campaign.name == "Threshold Discount"
    assert campaign.threshold_amount == 100.0
    assert campaign.threshold_discount_percentage == 10.0

def test_threshold_discount_campaign_request_invalid_threshold_amount():
    data = {
        "name": "Threshold Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "threshold_amount": -1.0,  # Invalid value
        "threshold_discount_percentage": 10.0
    }
    with pytest.raises(ValidationError):
        ThresholdDiscountCampaignRequest(**data)

def test_threshold_discount_campaign_request_invalid_discount_percentage():
    data = {
        "name": "Threshold Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "threshold_amount": 100.0,
        "threshold_discount_percentage": 150.0  # Invalid percentage
    }
    with pytest.raises(ValidationError):
        ThresholdDiscountCampaignRequest(**data)

def test_campaign_response_valid():
    data = {
        "id": generate_uuid(),
        "name": "Campaign A",
        "is_active": True,
        "start_date": datetime.now(),
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "type": "combo",
        "details": {"product_ids": [generate_uuid()]}
    }
    campaign_response = CampaignResponse(**data)
    assert campaign_response.id
    assert campaign_response.name == "Campaign A"
    assert campaign_response.is_active is True
    assert campaign_response.type == "combo"
    assert "product_ids" in campaign_response.details


def test_campaign_response_invalid_data():
    data = {
        "id": generate_uuid(),
        "name": "Campaign A",
        "is_active": True,
        "start_date": datetime.now(),
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "type": "combo",
        "details": {"product_ids": []}
    }
    campaign_response = CampaignResponse(**data)
    assert campaign_response.details["product_ids"] == []

def test_buy_n_get_n_campaign_request_invalid_required_quantity_zero():
    data = {
        "name": "Buy 1 Get 1 Free",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_id": generate_uuid(),
        "required_quantity": 0
    }
    with pytest.raises(ValidationError):
        BuyNGetNCampaignRequest(**data)

def test_buy_n_get_n_campaign_request_invalid_required_quantity_negative():
    data = {
        "name": "Buy 1 Get 1 Free",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_id": generate_uuid(),
        "required_quantity": -1
    }
    with pytest.raises(ValidationError):
        BuyNGetNCampaignRequest(**data)

def test_combo_campaign_request_invalid_discount_percentage_zero_or_negative():
    data = {
        "name": "Combo Deal",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid(), generate_uuid()],
        "discount_percentage": 0.0
    }
    with pytest.raises(ValidationError):
        ComboCampaignRequest(**data)

def test_combo_campaign_request_invalid_discount_percentage_more_than_100():
    data = {
        "name": "Combo Deal",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid(), generate_uuid()],
        "discount_percentage": 110.0
    }
    with pytest.raises(ValidationError):
        ComboCampaignRequest(**data)

def test_product_discount_campaign_request_invalid_discount_perc_zero_or_negative():
    data = {
        "name": "Product Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid()],
        "discount_percentage": 0.0
    }
    with pytest.raises(ValidationError):
        ProductDiscountCampaignRequest(**data)

def test_product_discount_campaign_request_invalid_discount_percentage_more_than_100():
    data = {
        "name": "Product Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "product_ids": [generate_uuid()],
        "discount_percentage": 105.0
    }
    with pytest.raises(ValidationError):
        ProductDiscountCampaignRequest(**data)

def test_threshold_discount_campaign_request_invalid_threshold_amount_zero_or_neg():
    data = {
        "name": "Threshold Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "threshold_amount": 0.0,
        "threshold_discount_percentage": 10.0
    }
    with pytest.raises(ValidationError):
        ThresholdDiscountCampaignRequest(**data)

def test_threshold_discount_campaign_request_invalid_threshold_disc_perc_zero_or_neg():
    data = {
        "name": "Threshold Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "threshold_amount": 100.0,
        "threshold_discount_percentage": 0.0
    }
    with pytest.raises(ValidationError):
        ThresholdDiscountCampaignRequest(**data)

def test_threshold_disc_campaign_request_invalid_threshold_disc_perc_more_than_100():
    data = {
        "name": "Threshold Discount",
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=30),
        "threshold_amount": 100.0,
        "threshold_discount_percentage": 150.0
    }
    with pytest.raises(ValidationError):
        ThresholdDiscountCampaignRequest(**data)
