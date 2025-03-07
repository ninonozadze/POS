import sqlite3
from datetime import datetime
from sqlite3 import Connection
from typing import List, Optional, Callable
from uuid import UUID

from app.domain.models.shift import Shift
from app.domain.shared.status import Status

from .base_repository import BaseRepository


class ShiftRepository(BaseRepository):
    def __init__(self,
                 connection_factory: Callable[[], Connection]):
        super().__init__(connection_factory, "shifts")

    def create_table(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS shifts (
            id TEXT NOT NULL PRIMARY KEY,
            shift_number INTEGER NOT NULL,
            cashier_id TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT,
            status TEXT NOT NULL
        )
        """
        with self.get_connection() as conn:
            conn.execute(query)

    def create_shift(self, shift: Shift) -> int | None:
        return self._create(
            ("id", "shift_number", "cashier_id", "start_time", "status"),
            (
                str(shift.id),
                shift.shift_number,
                str(shift.cashier_id),
                shift.start_time.isoformat(),
                shift.status.value
            )
        )

    def get_shift(self, shift_id: UUID) -> Optional[Shift]:
        result = self._read(str(shift_id))
        if result is None:
            return None

        (id_str, shift_number, cashier_id_str,
         start_time_str, end_time_str, status_str) = result

        return Shift(
            id=UUID(id_str),
            shift_number=shift_number,
            cashier_id=UUID(cashier_id_str),
            start_time=datetime.fromisoformat(start_time_str),
            end_time=datetime.fromisoformat(end_time_str) if end_time_str else None,
            status=Status(status_str)
        )

    def update_shift(self, shift: Shift) -> None:
        updates = {
            "status": shift.status.value,
            "end_time": shift.end_time.isoformat() if shift.end_time else None
        }
        self._update(str(shift.id), updates)

    def get_open_shift_by_cashier(self, cashier_id: UUID) -> Optional[Shift]:
        query = f"""SELECT * FROM {self.table_name} 
                  WHERE cashier_id = ? AND status = ?"""

        with self.get_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute(query, (str(cashier_id), Status.OPEN.value)).fetchone()

        if not row:
            return None

        (id_str, shift_number, cashier_id_str,
         start_time_str, end_time_str, status_str) = row

        return Shift(
            id=UUID(id_str),
            shift_number=shift_number,
            cashier_id=UUID(cashier_id_str),
            start_time=datetime.fromisoformat(start_time_str),
            end_time=datetime.fromisoformat(end_time_str) if end_time_str else None,
            status=Status(status_str)
        )

    def get_next_shift_number(self) -> int:
        query = f"SELECT MAX(shift_number) FROM {self.table_name}"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            result = cursor.execute(query).fetchone()
            max_number = result[0] if result and result[0] is not None else 0

        return max_number + 1

    def list(self) -> List[Shift]:
        result: List[Shift] = []
        rows = self._list_all()
        for row in rows:
            result.append(Shift(*row))
        return result