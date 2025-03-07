from uuid import uuid4

import pytest

from app.domain.dto.receipt_dto import (
    AddItemRequest,
    CloseReceiptRequest,
    DiscountRequest,
    GetReceiptQuotesResponse,
    GetReceiptResponse,
    PaymentRequest,
    PaymentResponse,
    ReceiptItemResponse,
    ReceiptResponse,
)
from app.domain.shared.currency import Currency


def test_add_item_request_valid():
    data = {
        "product_id": uuid4(),
        "quantity": 2
    }
    request = AddItemRequest(**data)
    assert request.quantity == 2


def test_add_item_request_invalid_quantity():
    data = {
        "product_id": uuid4(),
        "quantity": 0  # Invalid quantity
    }
    with pytest.raises(ValueError):
        AddItemRequest(**data)


def test_close_receipt_request_valid():
    request = CloseReceiptRequest()
    assert request.currency == Currency.GEL


def test_discount_request_valid():
    data = {
        "amount": 20.0
    }
    request = DiscountRequest(**data)
    assert request.amount == 20.0


def test_discount_request_invalid_amount():
    data = {
        "amount": -10.0
    }
    with pytest.raises(ValueError):
        DiscountRequest(**data)


def test_payment_request_valid():
    data = {
        "receipt_id": uuid4(),
        "amount": 100.0,
        "currency": Currency.GEL
    }
    request = PaymentRequest(**data)
    assert request.amount == 100.0
    assert request.currency == Currency.GEL


def test_payment_request_invalid_amount():
    data = {
        "receipt_id": uuid4(),
        "amount": -10.0,
        "currency": Currency.GEL
    }
    with pytest.raises(ValueError):
        PaymentRequest(**data)


def test_payment_request_invalid_currency():
    data = {
        "receipt_id": uuid4(),
        "amount": 100.0,
        "currency": "INVALID"
    }
    with pytest.raises(ValueError):
        PaymentRequest(**data)


def test_payment_response_valid():
    data = {
        "receipt_id": uuid4(),
        "status": "success",
        "message": "Payment processed"
    }
    response = PaymentResponse(**data)
    assert response.status == "success"
    assert response.message == "Payment processed"


def test_receipt_item_response_valid():
    data = {
        "id": uuid4(),
        "product_id": uuid4(),
        "quantity": 2,
        "unit_price": 10.0,
        "total_price": 20.0,
        "final_price": 18.0,
        "discount": 2.0
    }
    response = ReceiptItemResponse(**data)
    assert response.quantity == 2
    assert response.unit_price == 10.0
    assert response.discount == 2.0


def test_receipt_response_valid():
    data = {
        "id": uuid4(),
        "cashier_id": uuid4(),
        "shift_id": uuid4(),
        "customer_id": uuid4(),
        "total_price": 100.0,
        "final_price": 90.0,
        "currency": Currency.GEL,
        "is_closed": True,
        "discount": 10.0,
        "items": []
    }
    response = ReceiptResponse(**data)
    assert response.id
    assert response.total_price == 100.0
    assert response.is_closed is True
    assert len(response.items) == 0


def test_get_receipt_response_valid():
    receipt_data = {
        "id": uuid4(),
        "cashier_id": uuid4(),
        "shift_id": uuid4(),
        "total_price": 100.0,
        "final_price": 90.0,
        "currency": Currency.GEL,
        "is_closed": True,
        "items": []
    }
    data = {
        "receipt": receipt_data,
        "discounted_amount": 10.0
    }
    response = GetReceiptResponse(**data)
    assert response.discounted_amount == 10.0
    assert response.receipt.total_price == 100.0


def test_get_receipt_quotes_response_valid():
    data = {
        "quotes": {
            Currency.GEL: 1.0,
            Currency.USD: 0.35
        }
    }
    response = GetReceiptQuotesResponse(**data)
    assert response.quotes[Currency.GEL] == 1.0
    assert response.quotes[Currency.USD] == 0.35
