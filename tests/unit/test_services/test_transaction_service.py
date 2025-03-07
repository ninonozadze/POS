import unittest
from datetime import datetime
from unittest.mock import MagicMock
from uuid import UUID, uuid4

from app.domain.shared.currency import Currency
from app.infra.repositories.transaction_repository import TransactionRepository
from app.service.transaction_service import TransactionService


class TestTransactionService(unittest.TestCase):

    def setUp(self):
        self.transaction_repo_mock = MagicMock(TransactionRepository)
        self.transaction_service = TransactionService(self.transaction_repo_mock)

    def test_create_transaction_with_all_parameters(self):
        # Arrange
        receipt_id = uuid4()
        amount = 100.0
        currency = Currency.USD
        customer_id = uuid4()
        transaction_date = datetime.now()

        self.transaction_repo_mock.create_transaction.return_value = uuid4()

        transaction_id = self.transaction_service.create_transaction(
            receipt_id=receipt_id,
            amount=amount,
            currency=currency,
            customer_id=customer_id,
            transaction_date=transaction_date
        )

        self.transaction_repo_mock.create_transaction.assert_called_once_with(
            customer_id=customer_id,
            receipt_id=receipt_id,
            currency=currency,
            amount=amount,
            transaction_date=transaction_date
        )
        self.assertIsInstance(transaction_id, UUID)

    def test_create_transaction_without_customer_id_and_transaction_date(self):
        receipt_id = uuid4()
        amount = 50.0
        currency = Currency.EUR

        self.transaction_repo_mock.create_transaction.return_value = uuid4()

        transaction_id = self.transaction_service.create_transaction(
            receipt_id=receipt_id,
            amount=amount,
            currency=currency
        )

        self.transaction_repo_mock.create_transaction.assert_called_once_with(
            customer_id=None,
            receipt_id=receipt_id,
            currency=currency,
            amount=amount,
            transaction_date=None
        )
        self.assertIsInstance(transaction_id, UUID)

if __name__ == '__main__':
    unittest.main()
