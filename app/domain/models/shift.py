from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from app.domain.shared.status import Status


@dataclass
class Shift:
    id: UUID
    shift_number: int
    cashier_id: UUID
    start_time: datetime
    end_time: datetime = None
    status: Status = Status.OPEN

    @classmethod
    def create(cls, cashier_id: UUID, shift_number: int):
        return cls(
            id=uuid4(),
            shift_number=shift_number,
            cashier_id=cashier_id,
            start_time=datetime.now()
        )

    def close(self):
        self.status = Status.CLOSED
        self.end_time = datetime.now()
