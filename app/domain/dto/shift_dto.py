from datetime import datetime
from typing import Optional

from pydantic import UUID4, BaseModel

from app.domain.shared.status import Status


class OpenShiftRequest(BaseModel):
    cashier_id: UUID4


class ShiftResponse(BaseModel):
    id: UUID4
    shift_number: int
    cashier_id: UUID4
    start_time: datetime
    end_time: Optional[datetime] = None
    status: Status