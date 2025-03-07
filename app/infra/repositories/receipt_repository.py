import sqlite3
from decimal import Decimal
from sqlite3 import Connection
from typing import Callable, List, Optional
from uuid import UUID

from app.domain.models.receipt import Receipt, ReceiptItem
from app.domain.shared.currency import Currency

from .base_repository import BaseRepository


class ReceiptRepository(BaseRepository):
    def __init__(self, connection_factory: Callable[[], Connection]):
        super().__init__(connection_factory, "receipts")

    def create_tables(self) -> None:
        receipt_query = """
        CREATE TABLE IF NOT EXISTS receipts (
            id TEXT NOT NULL PRIMARY KEY,
            customer_id TEXT,
            cashier_id TEXT NOT NULL,
            shift_id TEXT NOT NULL,
            total_price REAL NOT NULL,
            final_price REAL NOT NULL,
            currency TEXT NOT NULL,
            is_closed BOOLEAN NOT NULL,
            FOREIGN KEY (shift_id) REFERENCES shifts (id)
        )
        """
        items_query = """
        CREATE TABLE IF NOT EXISTS receipt_items (
            id TEXT NOT NULL PRIMARY KEY,
            receipt_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            final_price REAL NOT NULL,
            FOREIGN KEY (receipt_id) REFERENCES receipts (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
        """
        with self.get_connection() as conn:
            conn.execute(receipt_query)
            conn.execute(items_query)

    def create_receipt(self, receipt: Receipt) -> int | None:
        return self._create(
            ("id", "customer_id", "cashier_id", "shift_id",
             "total_price", "final_price", "currency", "is_closed"),
            (
                str(receipt.id),
                str(receipt.customer_id) if receipt.customer_id else None,
                str(receipt.cashier_id),
                str(receipt.shift_id),
                receipt.total_price,
                receipt.final_price,
                receipt.currency.value,
                receipt.is_closed
            )
        )

    def get_receipt(self, receipt_id: UUID) -> Optional[Receipt]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = f"SELECT * FROM {self.table_name} WHERE id = ?"
            row = cursor.execute(query, (str(receipt_id),)).fetchone()

            if not row:
                return None

            (id_str, customer_id_str, cashier_id_str, shift_id_str,
             total_price, final_price, currency_str, is_closed) = row

            receipt = Receipt(
                id=UUID(id_str),
                customer_id=UUID(customer_id_str) if customer_id_str else None,
                cashier_id=UUID(cashier_id_str),
                shift_id=UUID(shift_id_str),
                total_price=total_price,
                final_price=final_price,
                currency=Currency(currency_str),
                is_closed=bool(is_closed)
            )

            # Get receipt items
            items = self.get_receipt_items(receipt_id)
            receipt.items = items

            return receipt

    def update_receipt(self, receipt: Receipt) -> None:
        updates = {
            "total_price": receipt.total_price,
            "final_price": receipt.final_price,
            "currency": receipt.currency.value,
            "is_closed": receipt.is_closed
        }
        self._update(str(receipt.id), updates)

    def add_receipt_item(self, item: ReceiptItem) -> int | None:
        query = """INSERT INTO receipt_items 
        (id, receipt_id, product_id, quantity, unit_price, total_price, final_price)
                  VALUES (?, ?, ?, ?, ?, ?, ?)"""

        try:
            with self.get_connection() as conn:
                item_cursor = conn.cursor()
                item_cursor.execute(query, (
                    str(item.id),
                    str(item.receipt_id),
                    str(item.product_id),
                    item.quantity,
                    item.unit_price,
                    item.total_price,
                    item.final_price
                ))
                return item_cursor.lastrowid
        except sqlite3.IntegrityError:
            return 0

    def get_receipt_items(self, receipt_id: UUID) -> List[ReceiptItem]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM receipt_items WHERE receipt_id = ?"
            rows = cursor.execute(query, (str(receipt_id),)).fetchall()

            items = []
            for row in rows:
                (id_str, receipt_id_str, product_id_str,
                 quantity, unit_price, total_price, final_price) = row
                items.append(ReceiptItem(
                    id=UUID(id_str),
                    receipt_id=UUID(receipt_id_str),
                    product_id=UUID(product_id_str),
                    quantity=quantity,
                    unit_price=Decimal(unit_price),
                    total_price=total_price,
                    final_price=final_price
                ))

            return items

    def get_open_receipts_by_shift(self, shift_id: UUID) -> List[Receipt]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = (f"SELECT * FROM {self.table_name} WHERE shift_id = ? AND "
                     f"is_closed = 0")
            rows = cursor.execute(query, (str(shift_id),)).fetchall()

            receipts = []
            for row in rows:
                (id_str, customer_id_str, cashier_id_str, shift_id_str,
                 total_price, final_price, currency_str, is_closed) = row

                receipt = Receipt(
                    id=UUID(id_str),
                    customer_id=UUID(customer_id_str) if customer_id_str else None,
                    cashier_id=UUID(cashier_id_str),
                    shift_id=UUID(shift_id_str),
                    total_price=total_price,
                    final_price=final_price,
                    currency=Currency(currency_str),
                    is_closed=bool(is_closed)
                )

                # Get the items for this receipt
                receipt.items = self.get_receipt_items(UUID(id_str))
                receipts.append(receipt)

            return receipts
