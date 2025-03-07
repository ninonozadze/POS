import sqlite3
import uuid
from decimal import Decimal
from typing import Dict, Generator
from typing import Callable

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.domain.models.receipt import Receipt
from app.domain.shared.currency import Currency
from app.infra.external_services.rate_service import RateService
from app.infra.dependencies import get_db_connection
from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService

customer_api = APIRouter()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect("db.sqlite3")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def get_receipt_service(conn: sqlite3.Connection = Depends(get_db)) -> ReceiptService:
    receipt_repo = ReceiptRepository(conn)
    product_repo = ProductRepository(conn)
    shift_repo = ShiftRepository(conn)

    shift_service = ShiftService(shift_repo)

    return ReceiptService(receipt_repo,
                          product_repo,
                          shift_service)


class GetReceiptResponse(BaseModel):
    receipt: Receipt
    discounted_amount: float


@customer_api.get("/receipt/{receipt_id}", response_model=GetReceiptResponse)
def get_receipt(receipt_id: uuid.UUID,
                receipt_service: ReceiptService = Depends(
                    get_receipt_service)) -> GetReceiptResponse:
    receipt = receipt_service.get_receipt(receipt_id)

    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found")

    return GetReceiptResponse(
        receipt=receipt,
        discounted_amount=0
    )

class GetReceiptQuotesResponse(BaseModel):
    quotes: Dict[Currency, Decimal]

@customer_api.get("/receipt/{receipt_id}/quotes")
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
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> PaymentResponse:
    receipt = receipt_service.get_receipt(payment.receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")

    if payment.currency.name not in Currency.__members__:
        raise HTTPException(status_code=400, detail="Invalid currency")

    # Process Payment
    # maybe add some logic, save transfer in db or something

    return PaymentResponse(
        receipt_id=payment.receipt_id,
        status="success",
        message=f"Payment of {payment.amount} {payment.currency} received successfully."
    )