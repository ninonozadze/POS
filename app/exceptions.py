from typing import Any, Dict, Optional

from fastapi import HTTPException, status


class BaseAPIException(HTTPException):
    def __init__(
            self,
            status_code: int,
            code: str,
            message: str,
            details: Optional[Dict[str, Any]] = None
    ):
        self.code = code
        self.details = details or {}

        super().__init__(
            status_code=status_code,
            detail={
                "code": code,
                "message": message,
                "details": self.details
            }
        )


# 400 Bad Request Errors
class ValidationError(BaseAPIException):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="VALIDATION_ERROR",
            message=message,
            details=details
        )


class InvalidCurrencyError(BaseAPIException):
    def __init__(self, currency: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="INVALID_CURRENCY",
            message=f"Currency '{currency}' is not supported",
            details={"provided_currency": currency}
        )


class InsufficientPaymentError(BaseAPIException):
    def __init__(self, required: float, provided: float, currency: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="INSUFFICIENT_PAYMENT",
            message=f"Payment amount is insufficient. Required: {required:.2f} "
                    f"{currency}",
            details={
                "required_amount": required,
                "provided_amount": provided,
                "currency": currency
            }
        )


class ReceiptClosedError(BaseAPIException):
    def __init__(self, receipt_id: str, operation: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="RECEIPT_CLOSED",
            message=f"Cannot {operation} on a closed receipt",
            details={"receipt_id": receipt_id}
        )


class ExcessiveDiscountError(BaseAPIException):
    def __init__(self, total_price: float, discount: float):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="EXCESSIVE_DISCOUNT",
            message="Discount amount cannot exceed total price",
            details={
                "total_price": total_price,
                "requested_discount": discount
            }
        )


# 404 Not Found Errors
class ResourceNotFoundError(BaseAPIException):
    def __init__(self, resource_type: str, resource_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            code="RESOURCE_NOT_FOUND",
            message=f"{resource_type} with id '{resource_id}' not found",
            details={
                "resource_type": resource_type,
                "resource_id": resource_id
            }
        )


# 409 Conflict Errors
class DuplicateResourceError(BaseAPIException):
    def __init__(self, resource_type: str, field: str, value: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            code="DUPLICATE_RESOURCE",
            message=f"{resource_type} with {field} '{value}' already exists",
            details={
                "resource_type": resource_type,
                "field": field,
                "value": value
            }
        )


# 500 Server Errors
class DatabaseError(BaseAPIException):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            code="DATABASE_ERROR",
            message=message,
            details=details
        )
