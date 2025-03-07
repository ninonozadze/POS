import uuid
from datetime import datetime
from sqlite3 import Connection
from typing import Callable, Optional

from app.domain.shared.currency import Currency
from app.infra.repositories.base_repository import BaseRepository


class TransactionRepository(BaseRepository):
    def __init__(self,
                 connection_factory: Callable[[], Connection]):
        super().__init__(connection_factory, "transactions")

    def create_table(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS transactions (
            id TEXT NOT NULL PRIMARY KEY,
            customer_id TEXT,
            receipt_id TEXT NOT NULL,
            currency TEXT NOT NULL,
            amount REAL NOT NULL,
            transaction_date TEXT NOT NULL,
            FOREIGN KEY (receipt_id) REFERENCES receipts (id)
        )
        """
        with self.get_connection() as conn:
            conn.execute(query)

    def create_transaction(self,
                           receipt_id: uuid.UUID,
                           amount: float,
                           currency: Currency,
                           customer_id: Optional[uuid.UUID] = None,
                           transaction_date: Optional[datetime] = None
                           ) -> uuid.UUID:
        if transaction_date is None:
            transaction_date = datetime.now()

        transaction_id = uuid.uuid4()

        try:
            self._create(
                ("id",
                 "customer_id",
                 "receipt_id",
                 "currency",
                 "amount",
                 "transaction_date"),
                (
                    str(transaction_id),
                    str(customer_id) if customer_id else None,
                    str(receipt_id),
                    currency.value,
                    amount,
                    transaction_date.isoformat()
                )
            )
            return transaction_id
        except Exception:
            return uuid.UUID(int=0)
