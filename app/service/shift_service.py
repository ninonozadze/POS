from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from app.domain.models.shift import Shift
from app.domain.shared.status import Status
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository


class ShiftService:
    def __init__(self,
                 shift_repository: ShiftRepository,
                 receipt_repository: ReceiptRepository):
        self.shift_repository = shift_repository
        self.receipt_repository = receipt_repository

    def open_shift(self, cashier_id: UUID) -> Shift:
        existing_shift = self.shift_repository.get_open_shift_by_cashier(cashier_id)
        if existing_shift:
            raise ValueError(f"Cashier <{cashier_id}> already has an open shift")

        next_shift_number = self.shift_repository.get_next_shift_number()

        shift = Shift.create(cashier_id=cashier_id, shift_number=next_shift_number)
        self.shift_repository.create_shift(shift)

        return shift

    def get_shift(self, shift_id: UUID) -> Optional[Shift]:
        return self.shift_repository.get_shift(shift_id)

    def close_shift(self, shift_id: UUID) -> Shift:
        shift = self.get_shift(shift_id)
        if not shift:
            raise ValueError(f"Shift with id<{shift_id}> does not exist.")

        if shift.status == Status.CLOSED:
            raise ValueError("Shift is already closed")

        open_receipts = self.receipt_repository.get_open_receipts_by_shift(shift_id)
        if any(not receipt.is_closed for receipt in open_receipts):
            raise ValueError("Cannot close shift with open receipts")

        shift.close()
        self.shift_repository.update_shift(shift)

        return shift

    def get_open_shift_by_cashier(self, cashier_id: UUID) -> Optional[Shift]:
        return self.shift_repository.get_open_shift_by_cashier(cashier_id)

    def list_shifts(self) -> List[Shift]:
        return self.shift_repository.list()

    def get_shifts_by_cashier(self, cashier_id: UUID) -> List[Shift]:
        return self.shift_repository.get_shifts_by_cashier(cashier_id)

    def get_shifts_by_status(self, status: Status) -> List[Shift]:
        return self.shift_repository.get_shifts_by_status(status)

    def get_shifts_by_date_range(self, start_date: datetime, end_date: datetime) -> \
    List[Shift]:
        return self.shift_repository.get_shifts_by_date_range(start_date, end_date)

    def get_open_shifts(self) -> List[Shift]:
        return self.shift_repository.get_shifts_by_status(Status.OPEN)

    def get_closed_shifts(self) -> List[Shift]:
        return self.shift_repository.get_shifts_by_status(Status.CLOSED)

    def get_shift_summary(self, shift_id: UUID) -> Dict[str, Any]:
        shift = self.get_shift(shift_id)
        if not shift:
            raise ValueError(f"Shift with id<{shift_id}> does not exist.")

        # Get receipt data
        receipt_count = self.receipt_repository.get_receipt_count_by_shift(shift_id)
        sales_by_currency = self.receipt_repository.get_total_sales_by_shift(shift_id)
        item_counts = self.receipt_repository.get_item_count_by_shift(shift_id)
        total_discount = self.receipt_repository.get_total_discount_by_shift(shift_id)

        return {
            "shift": {
                "id": str(shift.id),
                "shift_number": shift.shift_number,
                "cashier_id": str(shift.cashier_id),
                "start_time": shift.start_time.isoformat(),
                "end_time": shift.end_time.isoformat() if shift.end_time else None,
                "status": shift.status.value
            },
            "receipts": {
                "count": receipt_count,
                "sales": {str(currency.value): amount for currency, amount in
                          sales_by_currency.items()},
                "total_discount": total_discount
            },
            "items": {str(product_id): quantity for product_id, quantity in
                      item_counts.items()}
        }

    def check_if_cashier_has_open_shifts(self, cashier_id: UUID) -> bool:
        shift = self.shift_repository.get_open_shift_by_cashier(cashier_id)
        return shift is not None

    def force_close_shift(self, shift_id: UUID) -> Shift:
        shift = self.get_shift(shift_id)
        if not shift:
            raise ValueError(f"Shift with id<{shift_id}> does not exist.")

        if shift.status == Status.CLOSED:
            raise ValueError("Shift is already closed")

        # Close all open receipts in this shift first
        open_receipts = self.receipt_repository.get_open_receipts_by_shift(shift_id)
        for receipt in open_receipts:
            if not receipt.is_closed:
                receipt.close()
                self.receipt_repository.update_receipt(receipt)

        # Now close the shift
        shift.close()
        self.shift_repository.update_shift(shift)

        return shift