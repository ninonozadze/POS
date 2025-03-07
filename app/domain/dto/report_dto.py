from typing import Any, Dict, List

from pydantic import UUID4, BaseModel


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
    shift_id: UUID4
    status: str
    n_receipts: int
    items: List[ItemQuantity]
    revenue: RevenueByCurrency

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ShiftReportResponse":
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
