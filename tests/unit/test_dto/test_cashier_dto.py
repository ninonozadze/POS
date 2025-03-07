from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.domain.dto.cashier_dto import (
    BuyNGetNRequest,
    ComboDiscountRequest,
    ItemDiscountRequest,
    ThresholdDiscountRequest,
    UpdateItemQuantityRequest,
)


def test_item_discount_request_valid():
    product_id = uuid4()
    discount_request = ItemDiscountRequest(product_id=product_id,
                                           discount_percentage=50.0)
    assert discount_request.product_id == product_id
    assert discount_request.discount_percentage == 50.0


def test_item_discount_request_invalid_discount_percentage():
    with pytest.raises(ValidationError):
        ItemDiscountRequest(product_id=uuid4(), discount_percentage=150.0)


def test_threshold_discount_request_valid():
    discount_request = ThresholdDiscountRequest(threshold_amount=100.0,
                                                discount_percentage=20.0)
    assert discount_request.threshold_amount == 100.0
    assert discount_request.discount_percentage == 20.0


def test_threshold_discount_request_invalid_threshold_amount():
    with pytest.raises(ValidationError):
        ThresholdDiscountRequest(threshold_amount=-1.0, discount_percentage=20.0)


def test_threshold_discount_request_invalid_discount_percentage():
    with pytest.raises(ValidationError):
        ThresholdDiscountRequest(threshold_amount=100.0, discount_percentage=150.0)


def test_buy_n_get_n_request_valid():
    product_id = uuid4()
    buy_n_get_n_request = BuyNGetNRequest(
        product_id=product_id, buy_quantity=2, get_quantity=1
    )
    assert buy_n_get_n_request.product_id == product_id
    assert buy_n_get_n_request.buy_quantity == 2
    assert buy_n_get_n_request.get_quantity == 1


def test_buy_n_get_n_request_invalid_quantity():
    with pytest.raises(ValidationError):
        BuyNGetNRequest(product_id=uuid4(), buy_quantity=-1, get_quantity=1)


def test_combo_discount_request_valid():
    product_ids = [uuid4(), uuid4()]
    combo_discount_request = ComboDiscountRequest(
        product_ids=product_ids, discount_percentage=25.0
    )
    assert combo_discount_request.product_ids == product_ids
    assert combo_discount_request.discount_percentage == 25.0


def test_combo_discount_request_invalid_product_ids():
    with pytest.raises(ValidationError):
        ComboDiscountRequest(product_ids=[uuid4()], discount_percentage=25.0)


def test_combo_discount_request_invalid_discount_percentage():
    with pytest.raises(ValidationError):
        ComboDiscountRequest(product_ids=[uuid4(), uuid4()], discount_percentage=150.0)


def test_update_item_quantity_request_valid():
    update_request = UpdateItemQuantityRequest(quantity=5)
    assert update_request.quantity == 5


def test_update_item_quantity_request_invalid_quantity():
    with pytest.raises(ValidationError):
        UpdateItemQuantityRequest(quantity=-1)


if __name__ == "__main__":
    pytest.main()
