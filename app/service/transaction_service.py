from datetime import datetime
from uuid import UUID

from app.domain.models.receipt import Transaction
from app.domain.shared.currency import Currency
from app.infra.repositories.transaction_repository import TransactionRepository


class TransactionService:
    def __init__(self, transaction_repository: TransactionRepository):
        self.shift_repository = transaction_repository

    def create_transaction(self,
                           customer_id: UUID | None,
                           receipt_id: UUID,
                           currency: Currency,
                           amount: float,
                           transaction_date: datetime
                           ) -> None:
        self.shift_repository.create_transaction(
            customer_id,
            receipt_id,
            currency,
            amount,
            transaction_date
        )


