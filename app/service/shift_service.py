from typing import List, Optional
from uuid import UUID

from app.domain.models.shift import Shift
from app.infra.repositories.shift_repository import ShiftRepository


class ShiftService:
    def __init__(self, shift_repository: ShiftRepository):
        self.shift_repository = shift_repository

    def open_shift(self, cashier_id: UUID) -> Shift:
        existing_shift = self.shift_repository.get_open_shift_by_cashier(cashier_id)
        if existing_shift:
            raise ValueError(f"Cashier {cashier_id} already has an open shift")

        shift_number = self.shift_repository.get_next_shift_number()

        shift = Shift.create(cashier_id, shift_number)
        self.shift_repository.create_shift(shift)

        return shift

    def close_shift(self, shift_id: UUID) -> Shift:
        shift = self.shift_repository.get_shift(shift_id)
        if not shift:
            raise ValueError(f"Shift {shift_id} not found")

        if shift.status.CLOSED:
            raise AttributeError(f"Shift {shift_id} is already closed")

        shift.close()
        self.shift_repository.update_shift(shift)

        return shift

    def get_shift(self, shift_id: UUID) -> Optional[Shift]:
        return self.shift_repository.get_shift(shift_id)

    def get_open_shift_by_cashier(self, cashier_id: UUID) -> Optional[Shift]:
        return self.shift_repository.get_open_shift_by_cashier(cashier_id)

    def list_shifts(self) -> List[Shift]:
        return self.shift_repository.list()
