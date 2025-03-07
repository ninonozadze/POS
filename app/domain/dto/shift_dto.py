from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel

from app.domain.shared.status import Status


class BaseModelV2(BaseModel):
    model_config = {"populate_by_name": True}


class OpenShiftRequest(BaseModelV2):
    cashier_id: UUID


class ShiftResponse(BaseModelV2):
    id: UUID
    shift_number: int
    cashier_id: UUID
    start_time: datetime
    end_time: Optional[datetime] = None
    status: Status

    @classmethod
    def from_domain(cls, shift: Any) -> "ShiftResponse":
        return cls(
            id=shift.id,
            shift_number=shift.shift_number,
            cashier_id=shift.cashier_id,
            start_time=shift.start_time,
            end_time=shift.end_time,
            status=shift.status
        )

    @classmethod
    def model_validate(cls, obj: Any, *, strict: Optional[bool] = None,
                       from_attributes: Optional[bool] = None,
                       context: Optional[Any] = None) -> "ShiftResponse":
        if isinstance(obj, dict):
            return super().model_validate(obj, strict=strict,
                                          from_attributes=from_attributes,
                                          context=context)
        return cls.from_domain(obj)
