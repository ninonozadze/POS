import sqlite3
from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.domain.shared.status import Status
from app.infra.repositories.product_repository import ProductRepository
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService

reports_api = APIRouter()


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


@reports_api.get("/x-report/{shift_id}")
def get_x_report(
    shift_id: UUID,
    shifts: ShiftService = Depends(shift_service),
    receipts: ReceiptService = Depends(receipt_service),
) -> JSONResponse:
    result = get_shift_report(shift_id, shifts, receipts)
    if result is None:
        return JSONResponse(
            status_code=404, content={"error": {"message": "Shift not found"}}
        )
    return JSONResponse(status_code=200, content=result)


@reports_api.post("/z-report/{shift_id}")
def get_z_report(
    shift_id: UUID,
    shifts: ShiftService = Depends(shift_service),
    receipts: ReceiptService = Depends(receipt_service),
) -> JSONResponse:
    try:
        shifts.close_shift(shift_id)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": {"message": str(e)}})
    except AttributeError:
        """do nothing"""

    result = get_shift_report(shift_id, shifts, receipts)
    return JSONResponse(status_code=200, content=result)


@reports_api.get("/sales")
def get_sales(
    shifts: ShiftService = Depends(shift_service),
    receipts: ReceiptService = Depends(receipt_service),
) -> JSONResponse:
    all_shifts = shifts.list_shifts()
    n_shifts = 0
    n_receipts = 0
    revenue: Dict[str, float] = {}
    for shift in all_shifts:
        if not shift.status == Status.CLOSED:
            continue
        n_shifts += 1

        # shift is closed, therefore all receipts are closed as well
        shift_receipts = receipts.get_receipts_by_shift(shift.id)
        n_receipts += len(shift_receipts)
        for receipt in shift_receipts:
            curr_total = revenue.get(receipt.currency.value)
            if curr_total is None:
                revenue[receipt.currency.value] = 0

            revenue[receipt.currency.value] += float(receipt.final_price)

    result = {
        "sales": {"n_shifts": n_shifts, "n_receipts": n_receipts, "revenue": revenue}
    }

    return JSONResponse(status_code=200, content=result)


def get_shift_report(
    shift_id: UUID, shifts: ShiftService, receipts: ReceiptService
) -> Dict[str, str | int | Dict[Any, Any]] | None:
    shift = shifts.get_shift(shift_id)
    if shift is None:
        return None

    shift_receipts = receipts.get_receipts_by_shift(shift_id)

    # dictionary of sold items ids -> quantity
    items: Dict[str, int] = {}
    revenue: Dict[str, float] = {}

    for receipt in shift_receipts:
        # process only closed receipts
        if not receipt.is_closed:
            continue

        for item in receipt.items:
            curr_quant = items.get(str(item.id))
            if curr_quant is None:
                items[str(item.id)] = 0
            items[str(item.id)] += item.quantity

        currency = receipt.currency.value
        curr_value = revenue.get(currency)
        if curr_value is None:
            revenue[currency] = 0

        revenue[currency] += float(receipt.final_price)

    result: Dict[str, int | str | Dict[Any, Any]] = {
        "shift_id": str(shift.id),
        "status": shift.status.value,
        "n_receipts": len(shift_receipts),
        "items": items,
        "revenue": revenue,
    }

    return result
