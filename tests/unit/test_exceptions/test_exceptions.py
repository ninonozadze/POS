from fastapi import status

from app.exceptions import (
    DatabaseError,
    DuplicateResourceError,
    ExcessiveDiscountError,
    InsufficientPaymentError,
    InvalidCurrencyError,
    ReceiptClosedError,
    ResourceNotFoundError,
    ValidationError,
)


def test_validation_error():
    message = "Invalid input data"
    error = ValidationError(message=message, details={"field": "name"})

    assert error.status_code == status.HTTP_400_BAD_REQUEST
    assert error.code == "VALIDATION_ERROR"
    assert error.detail["message"] == message
    assert error.detail["details"] == {"field": "name"}


def test_invalid_currency_error():
    currency = "XYZ"
    error = InvalidCurrencyError(currency=currency)

    assert error.status_code == status.HTTP_400_BAD_REQUEST
    assert error.code == "INVALID_CURRENCY"
    assert error.detail["message"] == f"Currency '{currency}' is not supported"
    assert error.detail["details"] == {"provided_currency": currency}


def test_insufficient_payment_error():
    required = 100.0
    provided = 50.0
    currency = "USD"
    error = InsufficientPaymentError(required=required,
                                     provided=provided,
                                     currency=currency)

    assert error.status_code == status.HTTP_400_BAD_REQUEST
    assert error.code == "INSUFFICIENT_PAYMENT"
    assert error.detail["message"] == (f"Payment amount is insufficient. "
                                       f"Required: {required:.2f} {currency}")
    assert error.detail["details"] == {
        "required_amount": required,
        "provided_amount": provided,
        "currency": currency
    }


def test_receipt_closed_error():
    receipt_id = "12345"
    operation = "update"
    error = ReceiptClosedError(receipt_id=receipt_id, operation=operation)

    assert error.status_code == status.HTTP_400_BAD_REQUEST
    assert error.code == "RECEIPT_CLOSED"
    assert error.detail["message"] == f"Cannot {operation} on a closed receipt"
    assert error.detail["details"] == {"receipt_id": receipt_id}


def test_excessive_discount_error():
    total_price = 200.0
    discount = 250.0
    error = ExcessiveDiscountError(total_price=total_price, discount=discount)

    assert error.status_code == status.HTTP_400_BAD_REQUEST
    assert error.code == "EXCESSIVE_DISCOUNT"
    assert error.detail["message"] == "Discount amount cannot exceed total price"
    assert error.detail["details"] == {
        "total_price": total_price,
        "requested_discount": discount
    }


def test_resource_not_found_error():
    resource_type = "Product"
    resource_id = "abc123"
    error = ResourceNotFoundError(resource_type=resource_type, resource_id=resource_id)

    assert error.status_code == status.HTTP_404_NOT_FOUND
    assert error.code == "RESOURCE_NOT_FOUND"
    assert error.detail["message"] == (f"{resource_type} "
                                       f"with id '{resource_id}' not found")
    assert error.detail["details"] == {
        "resource_type": resource_type,
        "resource_id": resource_id
    }


def test_duplicate_resource_error():
    resource_type = "Product"
    field = "sku"
    value = "12345"
    error = DuplicateResourceError(resource_type=resource_type,
                                   field=field,
                                   value=value)

    assert error.status_code == status.HTTP_409_CONFLICT
    assert error.code == "DUPLICATE_RESOURCE"
    assert error.detail["message"] == (f"{resource_type} "
                                       f"with {field} '{value}' already exists")
    assert error.detail["details"] == {
        "resource_type": resource_type,
        "field": field,
        "value": value
    }


def test_database_error():
    message = "Database connection failed"
    error = DatabaseError(message=message, details={"database": "main"})

    assert error.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert error.code == "DATABASE_ERROR"
    assert error.detail["message"] == message
    assert error.detail["details"] == {"database": "main"}
