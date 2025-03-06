from uuid import UUID

from app.domain.shared.status import Status


class Shift:
    shift_number: int
    cashier_id: UUID
    shift_status: Status
