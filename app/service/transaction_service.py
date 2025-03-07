from datetime import datetime
from typing import Optional
from uuid import UUID

from app.domain.shared.currency import Currency
from app.infra.repositories.transaction_repository import TransactionRepository


class TransactionService:
    def __init__(self, transaction_repo: TransactionRepository):
        self.transaction_repo = transaction_repo

    def create_transaction(self,
                           receipt_id: UUID,
                           amount: float,
                           currency: Currency,
                           customer_id: Optional[UUID] = None,
                           transaction_date: Optional[datetime] = None) -> UUID:
        return self.transaction_repo.create_transaction(
            customer_id=customer_id,
            receipt_id=receipt_id,
            currency=currency,
            amount=amount,
            transaction_date=transaction_date
        )