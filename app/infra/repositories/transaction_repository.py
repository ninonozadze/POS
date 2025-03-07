import uuid
from datetime import datetime
from sqlite3 import Connection
from typing import Callable, List, Optional
from .base_repository import BaseRepository
from ...domain.models.receipt import Transaction
from ...domain.shared.currency import Currency


class TransactionRepository(BaseRepository):
    def __init__(self,
                 connection_factory: Callable[[], Connection]):
        super().__init__(connection_factory, "transactions")

    def create_table(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS shifts (
            id TEXT NOT NULL PRIMARY KEY,
            customer_id TEXT,
            receipt_id TEXT,
            currency TEXT,
            amount real NOT NULL,
            transaction_date TEXT
        )
        """
        with self.get_connection() as conn:
            conn.execute(query)

    def create_transaction(self,
                           customer_id: uuid.UUID | None,
                           receipt_id: uuid.UUID,
                           currency: Currency,
                           amount: float,
                           transaction_date: datetime =
                           datetime.now()
                           ) ->  None:
        self._create(
            ("id",
             "customer_id",
             "receipt_id",
             "currency",
             "amount",
             "transaction_date"),
            (
                uuid.uuid4(),
                customer_id,
                receipt_id,
                currency,
                amount,
                str(transaction_date)
            )
        )

