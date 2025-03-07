from datetime import datetime
from sqlite3 import Connection
from typing import Callable, List, Optional
from uuid import UUID

from app.domain.models.shift import Shift
from app.domain.shared.status import Status

from .base_repository import BaseRepository


class ShiftRepository(BaseRepository):
    def __init__(self, connection_factory: Callable[[], Connection]):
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
        row = self._read(str(shift_id))
        if not row:
            return None

        return Shift(
            id=UUID(row['id']),
            shift_number=row['shift_number'],
            cashier_id=UUID(row['cashier_id']),
            start_time=datetime.fromisoformat(row['start_time']),
            end_time=datetime.fromisoformat(row['end_time']) if row[
                'end_time'] else None,
            status=Status(row['status'])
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

        return Shift(
            id=UUID(row['id']),
            shift_number=row['shift_number'],
            cashier_id=UUID(row['cashier_id']),
            start_time=datetime.fromisoformat(row['start_time']),
            end_time=datetime.fromisoformat(row['end_time']) if row[
                'end_time'] else None,
            status=Status(row['status'])
        )

    def get_next_shift_number(self) -> int:
        query = f"SELECT MAX(shift_number) as max_number FROM {self.table_name}"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            result = cursor.execute(query).fetchone()
            max_number = int(result['max_number'] if result and result[
                'max_number'] is not None else 0)

        return max_number + 1

    def list(self) -> List[Shift]:
        rows = self._list_all()
        result: List[Shift] = []

        for row in rows:
            shift = Shift(
                id=UUID(row['id']),
                shift_number=row['shift_number'],
                cashier_id=UUID(row['cashier_id']),
                start_time=datetime.fromisoformat(row['start_time']),
                end_time=datetime.fromisoformat(row['end_time']) if row[
                    'end_time'] else None,
                status=Status(row['status'])
            )
            result.append(shift)

        return result

    def get_shifts_by_cashier(self, cashier_id: UUID) -> List[Shift]:
        query = f"SELECT * FROM {self.table_name} WHERE cashier_id = ?"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(cashier_id),)).fetchall()

            shifts = []
            for row in rows:
                shift = Shift(
                    id=UUID(row['id']),
                    shift_number=row['shift_number'],
                    cashier_id=UUID(row['cashier_id']),
                    start_time=datetime.fromisoformat(row['start_time']),
                    end_time=datetime.fromisoformat(row['end_time']) if row[
                        'end_time'] else None,
                    status=Status(row['status'])
                )
                shifts.append(shift)

            return shifts

    def get_shifts_by_status(self, status: Status) -> List[Shift]:
        query = f"SELECT * FROM {self.table_name} WHERE status = ?"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (status.value,)).fetchall()

            shifts = []
            for row in rows:
                shift = Shift(
                    id=UUID(row['id']),
                    shift_number=row['shift_number'],
                    cashier_id=UUID(row['cashier_id']),
                    start_time=datetime.fromisoformat(row['start_time']),
                    end_time=datetime.fromisoformat(row['end_time']) if row[
                        'end_time'] else None,
                    status=Status(row['status'])
                )
                shifts.append(shift)

            return shifts

    def get_shifts_by_date_range(self, start_date: datetime, end_date: datetime) -> \
    List[Shift]:
        query = f"""SELECT * FROM {self.table_name} 
                  WHERE start_time >= ? AND start_time <= ?"""

        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (
            start_date.isoformat(), end_date.isoformat())).fetchall()

            shifts = []
            for row in rows:
                shift = Shift(
                    id=UUID(row['id']),
                    shift_number=row['shift_number'],
                    cashier_id=UUID(row['cashier_id']),
                    start_time=datetime.fromisoformat(row['start_time']),
                    end_time=datetime.fromisoformat(row['end_time']) if row[
                        'end_time'] else None,
                    status=Status(row['status'])
                )
                shifts.append(shift)

            return shifts