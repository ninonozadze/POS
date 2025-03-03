from datetime import datetime
from pydantic import BaseModel, UUID4
from typing import Optional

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