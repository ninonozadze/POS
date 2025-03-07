import sqlite3
from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.domain.dto.receipt_dto import (
    AddItemRequest,
    CloseReceiptRequest,
    CreateReceiptRequest,
)
from app.domain.models.receipt import Receipt, ReceiptItem
from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService

receipts_api = APIRouter()

def shift_service() -> ShiftService:
    conn = sqlite3.Connection("db.sqlite3")
    conn.row_factory = sqlite3.Row
    repo = ShiftRepository(conn)
    repo.create_table()
    return ShiftService(repo)


def receipt_service() -> ReceiptService:
    conn = sqlite3.Connection("db.sqlite3")
    conn.row_factory = sqlite3.Row

    receipt_repo = ReceiptRepository(conn)
    receipt_repo.create_tables()

    product_repo = ProductRepository(conn)
    product_repo.create_table()

    return ReceiptService(receipt_repo, product_repo, shift_service())

def format_receipt_item(item: ReceiptItem) -> Dict[str, Any]:
    return {
        "id": str(item.id),
        "product_id": str(item.product_id),
        "quantity": item.quantity,
        "total_price": item.total_price,
        "final_price": item.final_price
    }


def format_receipt_data(receipt: Receipt) -> Dict[str, Any]:
    return {
        "id": str(receipt.id),
        "cashier_id": str(receipt.cashier_id),
        "shift_id": str(receipt.shift_id),
        "customer_id": str(receipt.customer_id) if receipt.customer_id else None,
        "total_price": receipt.total_price,
        "final_price": receipt.final_price,
        "currency": receipt.currency.value,
        "is_closed": receipt.is_closed,
        "items": [format_receipt_item(item) for item in receipt.items]
    }


@receipts_api.post("")
def create_receipt(
        request: CreateReceiptRequest,
        service: ReceiptService = Depends(receipt_service)
) -> JSONResponse:
    try:
        receipt = service.create_receipt(request.cashier_id, request.customer_id)
        status_code = 201
        content = format_receipt_data(receipt)
    except ValueError as e:
        status_code = 400
        content = {"error": {"message": str(e)}}
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)


@receipts_api.post("/{receipt_id}/products")
def add_item_to_receipt(
        receipt_id: UUID,
        request: AddItemRequest,
        service: ReceiptService = Depends(receipt_service)
) -> JSONResponse:
    try:
        receipt = service.add_item_to_receipt(
            receipt_id,
            request.product_id,
            request.quantity
        )

        status_code = 200
        content = format_receipt_data(receipt)
    except ValueError as e:
        status_code = 400
        content = {"error": {"message": str(e)}}
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)


@receipts_api.post("/{receipt_id}/close")
def close_receipt(
        receipt_id: UUID,
        request: CloseReceiptRequest,
        service: ReceiptService = Depends(receipt_service)
) -> JSONResponse:
    try:
        receipt = service.close_receipt(receipt_id, request.currency)

        status_code = 200
        content = format_receipt_data(receipt)
    except ValueError as e:
        status_code = 400
        content = {"error": {"message": str(e)}}
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)


@receipts_api.get("/{receipt_id}")
def get_receipt(
        receipt_id: UUID,
        service: ReceiptService = Depends(receipt_service)
) -> JSONResponse:
    try:
        receipt = service.get_receipt(receipt_id)
        if not receipt:
            status_code = 404
            content = {"error":
                           {"message": f"Receipt with id<{receipt_id}> does not exist."}
                       }
        else:
            status_code = 200
            content = format_receipt_data(receipt)
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)