import unittest
from unittest.mock import MagicMock
from uuid import uuid4

from app.domain.shared.status import Status
from app.infra.repositories.receipt_repository import ReceiptRepository
from app.infra.repositories.shift_repository import ShiftRepository
from app.service.shift_service import ShiftService


class TestShiftService(unittest.TestCase):

    def setUp(self):
        self.shift_repo_mock = MagicMock(ShiftRepository)
        self.receipt_repo_mock = MagicMock(ReceiptRepository)
        self.shift_service = ShiftService(self.shift_repo_mock, self.receipt_repo_mock)

    def test_open_shift_when_no_open_shift_exists(self):
        cashier_id = uuid4()
        self.shift_repo_mock.get_open_shift_by_cashier.return_value = None
        self.shift_repo_mock.get_next_shift_number.return_value = 1
        self.shift_repo_mock.create_shift.return_value = None

        shift = self.shift_service.open_shift(cashier_id)

        self.shift_repo_mock.create_shift.assert_called_once()
        self.assertEqual(shift.cashier_id, cashier_id)

    def test_open_shift_when_open_shift_exists(self):
        cashier_id = uuid4()
        existing_shift = MagicMock()
        existing_shift.cashier_id = cashier_id
        self.shift_repo_mock.get_open_shift_by_cashier.return_value = existing_shift

        with self.assertRaises(ValueError):
            self.shift_service.open_shift(cashier_id)

    def test_close_shift_when_shift_does_not_exist(self):
        shift_id = uuid4()
        self.shift_repo_mock.get_shift.return_value = None

        with self.assertRaises(ValueError):
            self.shift_service.close_shift(shift_id)

    def test_close_shift_when_shift_is_already_closed(self):
        shift_id = uuid4()
        shift = MagicMock()
        shift.status = Status.CLOSED
        self.shift_repo_mock.get_shift.return_value = shift

        with self.assertRaises(ValueError):
            self.shift_service.close_shift(shift_id)

    def test_close_shift_with_open_receipts(self):
        shift_id = uuid4()
        shift = MagicMock()
        shift.status = Status.OPEN
        self.shift_repo_mock.get_shift.return_value = shift
        open_receipts = [MagicMock(is_closed=False)]
        self.receipt_repo_mock.get_open_receipts_by_shift.return_value = open_receipts

        with self.assertRaises(ValueError):
            self.shift_service.close_shift(shift_id)

    def test_close_shift_success(self):
        shift_id = uuid4()
        shift = MagicMock()
        shift.status = Status.OPEN
        self.shift_repo_mock.get_shift.return_value = shift
        self.receipt_repo_mock.get_open_receipts_by_shift.return_value = []

        shift = self.shift_service.close_shift(shift_id)

        self.shift_repo_mock.update_shift.assert_called_once()

    def test_get_open_shift_by_cashier(self):
        cashier_id = uuid4()
        shift = MagicMock()
        self.shift_repo_mock.get_open_shift_by_cashier.return_value = shift

        result = self.shift_service.get_open_shift_by_cashier(cashier_id)

        self.assertEqual(result, shift)


    def test_check_if_cashier_has_open_shifts(self):
        cashier_id = uuid4()
        self.shift_repo_mock.get_open_shift_by_cashier.return_value = None

        result = self.shift_service.check_if_cashier_has_open_shifts(cashier_id)

        self.assertFalse(result)

    def test_force_close_shift_when_shift_does_not_exist(self):
        shift_id = uuid4()
        self.shift_repo_mock.get_shift.return_value = None

        with self.assertRaises(ValueError):
            self.shift_service.force_close_shift(shift_id)

    def test_force_close_shift_when_shift_is_already_closed(self):
        shift_id = uuid4()
        shift = MagicMock()
        shift.status = Status.CLOSED
        self.shift_repo_mock.get_shift.return_value = shift

        with self.assertRaises(ValueError):
            self.shift_service.force_close_shift(shift_id)

    def test_force_close_shift_success(self):
        shift_id = uuid4()
        shift = MagicMock()
        shift.status = Status.OPEN
        self.shift_repo_mock.get_shift.return_value = shift
        open_receipts = [MagicMock(is_closed=False)]
        self.receipt_repo_mock.get_open_receipts_by_shift.return_value = open_receipts

        shift = self.shift_service.force_close_shift(shift_id)

        self.shift_repo_mock.update_shift.assert_called_once()

if __name__ == '__main__':
    unittest.main()
