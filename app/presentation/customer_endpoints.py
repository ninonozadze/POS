import uuid
from datetime import datetime
from typing import Dict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.domain.dto.receipt_dto import ReceiptItemResponse, ReceiptResponse
from app.domain.models.receipt import Receipt, ReceiptItem
from app.domain.shared.currency import Currency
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


class GetReceiptResponse(BaseModel):
    receipt: ReceiptResponse
    discounted_amount: float


@customer_api.get("/receipt/{receipt_id}", response_model=GetReceiptResponse)
def get_receipt(receipt_id: uuid.UUID,
                receipt_service: ReceiptService = Depends(get_receipt_service)
                ) -> GetReceiptResponse:
    receipt = receipt_service.get_receipt(receipt_id)

    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found")

    discounted_amount = receipt.total_price - receipt.final_price
    return GetReceiptResponse(
        receipt=format_receipt(receipt),
        discounted_amount=discounted_amount
    )


class GetReceiptQuotesResponse(BaseModel):
    quotes: Dict[Currency, float]


@customer_api.get("/receipt/{receipt_id}/quotes",
                  response_model=GetReceiptQuotesResponse)
def get_receipt_quotes(
        receipt_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service),
        rate_service: RateService = Depends(RateService)
) -> GetReceiptQuotesResponse:
    receipt = receipt_service.get_receipt(receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    to_pay = receipt.final_price
    rates_response = rate_service.get_payment_rates()

    response = {
        Currency.GEL: to_pay,
        Currency.USD: to_pay * rates_response[Currency.USD],
        Currency.EUR: to_pay * rates_response[Currency.EUR]
    }
    return GetReceiptQuotesResponse(quotes=response)


class PaymentRequest(BaseModel):
    receipt_id: uuid.UUID
    amount: float
    currency: Currency


class PaymentResponse(BaseModel):
    receipt_id: uuid.UUID
    status: str
    message: str


@customer_api.post("/receipt/pay", response_model=PaymentResponse)
def pay_receipt(
        payment: PaymentRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service),
        transaction_service: TransactionService = Depends(get_transaction_service)
) -> PaymentResponse:
    receipt = receipt_service.get_receipt(payment.receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    if payment.currency.name not in Currency.__members__:
        raise HTTPException(status_code=400, detail="Invalid currency")

    # Process Payment
    transaction_service.create_transaction(
        customer_id=receipt.customer_id,
        receipt_id=payment.receipt_id,
        currency=payment.currency,
        amount=payment.amount,
        transaction_date=datetime.now()
    )

    return PaymentResponse(
        receipt_id=payment.receipt_id,
        status="success",
        message=f"Payment of {payment.amount} {payment.currency} received successfully."
    )
