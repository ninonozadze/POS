import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import UUID4, BaseModel

from app.domain.dto.receipt_dto import (
    AddItemRequest,
    CloseReceiptRequest,
    CreateReceiptRequest,
    ReceiptItemResponse,
    ReceiptResponse,
)
from app.domain.dto.shift_dto import OpenShiftRequest, ShiftResponse
from app.domain.models.receipt import Receipt, ReceiptItem
from app.infra.dependencies import get_receipt_service, get_shift_service
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService

cashier_api = APIRouter()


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


# Shift endpoints
@cashier_api.post("/shift", response_model=ShiftResponse, status_code=201)
def open_shift(
        request: OpenShiftRequest,
        shift_service: ShiftService = Depends(get_shift_service)
) -> ShiftResponse:
    try:
        shift = shift_service.open_shift(request.cashier_id)
        return ShiftResponse(
            id=shift.id,
            shift_number=shift.shift_number,
            cashier_id=shift.cashier_id,
            start_time=shift.start_time,
            end_time=shift.end_time,
            status=shift.status
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/shift/{shift_id}/close", response_model=ShiftResponse)
def close_shift(
        shift_id: uuid.UUID,
        shift_service: ShiftService = Depends(get_shift_service)
) -> ShiftResponse:
    try:
        shift = shift_service.close_shift(shift_id)
        return ShiftResponse(
            id=shift.id,
            shift_number=shift.shift_number,
            cashier_id=shift.cashier_id,
            start_time=shift.start_time,
            end_time=shift.end_time,
            status=shift.status
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# Receipt endpoints
@cashier_api.post("/receipt", response_model=ReceiptResponse, status_code=201)
def create_receipt(
        request: CreateReceiptRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.create_receipt(request.cashier_id,
                                                 request.customer_id)
        return format_receipt(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/receipt/{receipt_id}/add-item", response_model=ReceiptResponse)
def add_item_to_receipt(
        receipt_id: uuid.UUID,
        request: AddItemRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.add_item_to_receipt(
            receipt_id,
            request.product_id,
            request.quantity
        )
        return format_receipt(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.post("/receipt/{receipt_id}/close", response_model=ReceiptResponse)
def close_receipt(
        receipt_id: uuid.UUID,
        request: CloseReceiptRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.close_receipt(receipt_id, request.currency)
        return format_receipt(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class DiscountRequest(BaseModel):
    amount: float


@cashier_api.post("/receipt/{receipt_id}/discount", response_model=ReceiptResponse)
def apply_discount(
        receipt_id: uuid.UUID,
        request: DiscountRequest,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    try:
        receipt = receipt_service.apply_discount(receipt_id, request.amount)
        return format_receipt(receipt)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@cashier_api.get("/receipt/{receipt_id}", response_model=ReceiptResponse)
def get_receipt(
        receipt_id: uuid.UUID,
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ReceiptResponse:
    receipt = receipt_service.get_receipt(receipt_id)
    if not receipt:
        raise HTTPException(status_code=404,
                            detail=f"Receipt with id<{receipt_id}> not found")
    return format_receipt(receipt)


class ShiftReceiptsResponse(BaseModel):
    shift_id: UUID4
    receipts: List[ReceiptResponse]


@cashier_api.get("/shift/{shift_id}/receipts", response_model=ShiftReceiptsResponse)
def get_shift_receipts(
        shift_id: uuid.UUID,
        shift_service: ShiftService = Depends(get_shift_service),
        receipt_service: ReceiptService = Depends(get_receipt_service)
) -> ShiftReceiptsResponse:
    shift = shift_service.get_shift(shift_id)
    if not shift:
        raise HTTPException(status_code=404,
                            detail=f"Shift with id<{shift_id}> not found")

    receipts = receipt_service.get_receipts_by_shift(shift_id)
    return ShiftReceiptsResponse(
        shift_id=shift_id,
        receipts=[format_receipt(receipt) for receipt in receipts]
    )
