import uuid
from datetime import datetime

from fastapi import APIRouter, Depends

from app.domain.dto.receipt_dto import (
    GetReceiptQuotesResponse,
    GetReceiptResponse,
    PaymentRequest,
    PaymentResponse,
    ReceiptItemResponse,
    ReceiptResponse,
)
from app.domain.models.receipt import Receipt, ReceiptItem
from app.domain.shared.currency import Currency
from app.exceptions import (
    InsufficientPaymentError,
    InvalidCurrencyError,
    ResourceNotFoundError,
)
from app.infra.dependencies import (
    get_receipt_service,
    get_transaction_service,
)
from app.infra.external_services.rate_service import RateService
from app.service.receipt_service import ReceiptService
from app.service.transaction_service import TransactionService

customer_api = APIRouter()


def format_receipt_item(item: ReceiptItem) -> ReceiptItemResponse:
    return ReceiptItemResponse(
        id=item.id,
        product_id=item.product_id,
        quantity=item.quantity,
        total_price=item.total_price,
        final_price=item.final_price,
        unit_price=item.unit_price
    )


def format_receipt(receipt: Receipt) -> ReceiptResponse:
    return ReceiptResponse(
        id=receipt.id,
        cashier_id=receipt.cashier_id,
        shift_id=receipt.shift_id,
        customer_id=receipt.customer_id,
        total_price=receipt.total_price,
        final_price=receipt.final_price,
        currency=receipt.currency,
        is_closed=receipt.is_closed,
        discount=receipt.discount,
        items=[format_receipt_item(item) for item in receipt.items]
    )


@customer_api.get("/receipt/{receipt_id}", response_model=GetReceiptResponse)
def get_receipt(receipt_id: uuid.UUID,
                receipt_service: ReceiptService = Depends(get_receipt_service)
                ) -> GetReceiptResponse:
    receipt = receipt_service.get_receipt(receipt_id)

    if receipt is None:
        raise ResourceNotFoundError("Receipt", str(receipt_id))

    discounted_amount = receipt.total_price - receipt.final_price
    return GetReceiptResponse(
        receipt=format_receipt(receipt),
        discounted_amount=discounted_amount
    )


@customer_api.get("/receipt/{receipt_id}/quotes",
                  response_model=GetReceiptQuotesResponse)
def get_receipt_quotes(
        receipt_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service),
        rate_service: RateService = Depends(RateService)
) -> GetReceiptQuotesResponse:
    receipt = receipt_service.get_receipt(receipt_id)
    if not receipt:
        raise ResourceNotFoundError("Receipt", str(receipt_id))

    to_pay = receipt.final_price
    rates_response = rate_service.get_payment_rates()

    response = {
        Currency.GEL: to_pay,
        Currency.USD: to_pay * rates_response[Currency.USD],
        Currency.EUR: to_pay * rates_response[Currency.EUR]
    }
    return GetReceiptQuotesResponse(quotes=response)


@customer_api.post("/receipt/pay", response_model=PaymentResponse)
def pay_receipt(
        payment: PaymentRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service),
        transaction_service: TransactionService = Depends(get_transaction_service)
) -> PaymentResponse:
    receipt = receipt_service.get_receipt(payment.receipt_id)
    if not receipt:
        raise ResourceNotFoundError("Receipt", str(payment.receipt_id))

    if receipt.is_closed:
        return PaymentResponse(
            receipt_id=payment.receipt_id,
            status="already_paid",
            message="This receipt has already been closed and paid."
        )

    if payment.currency.name not in Currency.__members__:
        raise InvalidCurrencyError(payment.currency.value)

    rate_service = RateService()
    rates = rate_service.get_payment_rates()

    required_amount = receipt.final_price
    if payment.currency != receipt.currency:
        if payment.currency == Currency.GEL:
            required_amount = receipt.final_price / rates[receipt.currency]
        else:
            amount_in_gel = receipt.final_price
            if receipt.currency != Currency.GEL:
                amount_in_gel = receipt.final_price / rates[receipt.currency]
            required_amount = amount_in_gel * rates[payment.currency]

    tolerance = 0.01
    if payment.amount < (required_amount - tolerance):
        raise InsufficientPaymentError(
            required=required_amount,
            provided=payment.amount,
            currency=payment.currency.value
        )

    # Process Payment
    transaction_service.create_transaction(
        customer_id=receipt.customer_id,
        receipt_id=payment.receipt_id,
        currency=payment.currency,
        amount=payment.amount,
        transaction_date=datetime.now()
    )

    # Close the receipt
    receipt_service.close_receipt(payment.receipt_id, payment.currency)

    return PaymentResponse(
        receipt_id=payment.receipt_id,
        status="success",
        message=f"Payment of {payment.amount} {payment.currency} received successfully."
    )
