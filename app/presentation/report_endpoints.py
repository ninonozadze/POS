from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import UUID4, BaseModel

from app.domain.shared.currency import Currency
from app.domain.shared.status import Status
from app.exceptions import ResourceNotFoundError
from app.infra.dependencies import (
    get_rates_service,
    get_receipt_service,
    get_shift_service,
)
from app.infra.external_services.rate_service import RateService
from app.service.receipt_service import ReceiptService
from app.service.shift_service import ShiftService

reports_api = APIRouter()


# Response Models
class RevenueByCurrency(BaseModel):
    """Revenue breakdown by currency"""
    GEL: float = 0.0
    USD: float = 0.0
    EUR: float = 0.0

    def __init__(self, **data: Any) -> None:
        super().__init__(**data)

    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> "RevenueByCurrency":
        result = cls()
        for currency, amount in data.items():
            if hasattr(result, currency):
                setattr(result, currency, amount)
        return result


class ItemQuantity(BaseModel):
    """Item quantity by ID"""
    item_id: str
    quantity: int


class ShiftReportResponse(BaseModel):
    """Response model for X and Z reports"""
    shift_id: UUID4
    status: str
    n_receipts: int
    items: List[ItemQuantity]
    revenue: RevenueByCurrency

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ShiftReportResponse":
        # Convert items dictionary to list of ItemQuantity objects
        items_list = [
            ItemQuantity(item_id=item_id, quantity=quantity)
            for item_id, quantity in data["items"].items()
        ]

        return cls(
            shift_id=data["shift_id"],
            status=data["status"],
            n_receipts=data["n_receipts"],
            items=items_list,
            revenue=RevenueByCurrency.from_dict(data["revenue"])
        )


class SalesReportResponse(BaseModel):
    """Response model for sales report"""
    n_shifts: int
    n_receipts: int
    revenue: RevenueByCurrency


# Endpoints
@reports_api.get("/x-report/{shift_id}", response_model=ShiftReportResponse)
def get_x_report(
        shift_id: UUID,
        shifts: ShiftService = Depends(get_shift_service),
        receipts: ReceiptService = Depends(get_receipt_service),
        rates: RateService = Depends(get_rates_service),
) -> ShiftReportResponse:
    result = get_shift_report(shift_id, shifts, receipts, rates)
    if result is None:
        raise ResourceNotFoundError("Shift", str(shift_id))

    return ShiftReportResponse.from_dict(result)


@reports_api.post("/z-report/{shift_id}", response_model=ShiftReportResponse)
def get_z_report(
        shift_id: UUID,
        shifts: ShiftService = Depends(get_shift_service),
        receipts: ReceiptService = Depends(get_receipt_service),
        rates: RateService = Depends(get_rates_service),
) -> ShiftReportResponse:
    try:
        shifts.close_shift(shift_id)
    except ValueError:
        raise ResourceNotFoundError("Shift", str(shift_id))
    except AttributeError:
        # Already closed, continue
        pass

    result = get_shift_report(shift_id, shifts, receipts, rates=rates)
    if result is None:
        raise ResourceNotFoundError("Shift", str(shift_id))

    return ShiftReportResponse.from_dict(result)


@reports_api.get("/sales", response_model=SalesReportResponse)
def get_sales(
        shifts: ShiftService = Depends(get_shift_service),
        receipts: ReceiptService = Depends(get_receipt_service),
) -> SalesReportResponse:
    all_shifts = shifts.list_shifts()
    n_shifts = 0
    n_receipts = 0
    revenue: Dict[str, float] = {}

    for shift in all_shifts:
        if shift.status != Status.CLOSED:
            continue

        n_shifts += 1

        shift_receipts = receipts.get_receipts_by_shift(shift.id)
        n_receipts += len(shift_receipts)

        for receipt in shift_receipts:
            currency = receipt.currency.value
            if currency not in revenue:
                revenue[currency] = 0.0

            revenue[currency] += float(receipt.final_price)

    return SalesReportResponse(
        n_shifts=n_shifts,
        n_receipts=n_receipts,
        revenue=RevenueByCurrency.from_dict(revenue)
    )


def get_shift_report(
        shift_id: UUID,
        shifts: ShiftService,
        receipts: ReceiptService,
        rates: RateService
) -> Optional[Dict[str, Any]]:
    shift = shifts.get_shift(shift_id)
    if shift is None:
        return None

    shift_receipts = receipts.get_receipts_by_shift(shift_id)

    items: Dict[str, int] = {}
    revenue: Dict[str, float] = {}

    for receipt in shift_receipts:
        # Process only closed receipts
        if not receipt.is_closed:
            continue

        for item in receipt.items:
            item_id = str(item.product_id)
            if item_id not in items:
                items[item_id] = 0
            items[item_id] += item.quantity

        currency = receipt.currency.value
        if currency not in revenue:
            revenue[currency] = 0.0

        revenue[currency] += (
            float(receipt.final_price
                  * rates.get_rate(Currency.GEL, receipt.currency)))

    result = {
        "shift_id": shift.id,
        "status": shift.status.value,
        "n_receipts": len([r for r in shift_receipts if r.is_closed]),
        "items": items,
        "revenue": revenue,
    }

    return result
