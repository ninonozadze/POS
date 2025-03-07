import unittest
from datetime import datetime
from uuid import UUID, uuid4

from app.domain.models.shift import Shift
from app.domain.shared.status import Status


class TestShift(unittest.TestCase):
    def test_create_shift(self):
        cashier_id = uuid4()
        shift_number = 1
        shift = Shift.create(cashier_id, shift_number)

        self.assertIsInstance(shift.id, UUID)
        self.assertEqual(shift.shift_number, shift_number)
        self.assertEqual(shift.cashier_id, cashier_id)
        self.assertIsInstance(shift.start_time, datetime)
        self.assertIsNone(shift.end_time)
        self.assertEqual(shift.status, Status.OPEN)

    def test_close_shift(self):
        cashier_id = uuid4()
        shift_number = 1
        shift = Shift.create(cashier_id, shift_number)

        shift.close()

        self.assertEqual(shift.status, Status.CLOSED)
        self.assertIsInstance(shift.end_time, datetime)
        self.assertGreaterEqual(shift.end_time, shift.start_time)


if __name__ == "__main__":
    unittest.main()
