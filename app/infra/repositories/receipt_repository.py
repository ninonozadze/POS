import sqlite3
from sqlite3 import Connection
from typing import Callable, Dict, List, Optional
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
            amount_paid REAL NOT NULL,
            currency TEXT NOT NULL,
            is_closed BOOLEAN NOT NULL,
            discount REAL DEFAULT 0,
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
            discount REAL DEFAULT 0,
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
             "total_price", "final_price", "currency", "is_closed", "discount",
             "amount_paid"),
            (
                str(receipt.id),
                str(receipt.customer_id) if receipt.customer_id else None,
                str(receipt.cashier_id),
                str(receipt.shift_id),
                receipt.total_price,
                receipt.final_price,
                receipt.currency.value,
                receipt.is_closed,
                receipt.discount,
                receipt.amount_paid
            )
        )

    def get_receipt(self, receipt_id: UUID) -> Optional[Receipt]:
        row = self._read(str(receipt_id))
        if not row:
            return None

        receipt = Receipt(
            id=UUID(row['id']),
            customer_id=UUID(row['customer_id']) if row['customer_id'] else None,
            cashier_id=UUID(row['cashier_id']),
            shift_id=UUID(row['shift_id']),
            total_price=row['total_price'],
            final_price=row['final_price'],
            currency=Currency(row['currency']),
            is_closed=bool(row['is_closed']),
            discount=row['discount']
        )

        receipt.items = self.get_receipt_items(receipt_id)
        return receipt

    def update_receipt(self, receipt: Receipt) -> Optional[Receipt]:
        updates = {
            "total_price": receipt.total_price,
            "final_price": receipt.final_price,
            "currency": receipt.currency.value,
            "is_closed": receipt.is_closed,
            "discount": receipt.discount,
            'amount_paid': receipt.amount_paid if receipt.amount_paid else '0.00'
        }
        self._update(str(receipt.id), updates)

        # Update each receipt item
        for item in receipt.items:
            item_updates = {
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "total_price": item.total_price,
                "discount": item.discount,
                "final_price": item.final_price
            }
            self._update_item(str(item.id), item_updates)

        receipt = self.get_receipt(receipt.id)
        return receipt

    def _update_item(self, item_id: str, updates: dict) -> None:
        """Update a receipt item in the database"""
        query = f"""
        UPDATE receipt_items
        SET {', '.join(f"{key} = ?" for key in updates.keys())}
        WHERE id = ?
        """
        params = list(updates.values()) + [item_id]

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)

    def add_receipt_item(self, item: ReceiptItem) -> int | None:
        query = """INSERT INTO receipt_items 
        (id, receipt_id, product_id, quantity, unit_price, total_price, final_price, 
        discount)
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (
                    str(item.id),
                    str(item.receipt_id),
                    str(item.product_id),
                    item.quantity,
                    item.unit_price,
                    item.total_price,
                    item.final_price,
                    item.discount
                ))
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return 0

    def get_receipt_items(self, receipt_id: UUID) -> List[ReceiptItem]:
        query = "SELECT * FROM receipt_items WHERE receipt_id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(receipt_id),)).fetchall()

            items = []
            for row in rows:
                items.append(ReceiptItem(
                    id=UUID(row['id']),
                    receipt_id=UUID(row['receipt_id']),
                    product_id=UUID(row['product_id']),
                    quantity=row['quantity'],
                    unit_price=row['unit_price'],
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    discount=row['discount']
                ))

            return items

    def get_open_receipts_by_shift(self, shift_id: UUID) -> List[Receipt]:
        query = f"SELECT * FROM {self.table_name} WHERE shift_id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(shift_id),)).fetchall()

            receipts = []
            for row in rows:
                receipt = Receipt(
                    id=UUID(row['id']),
                    customer_id=UUID(row['customer_id']) if row[
                        'customer_id'] else None,
                    cashier_id=UUID(row['cashier_id']),
                    shift_id=UUID(row['shift_id']),
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    currency=Currency(row['currency']),
                    is_closed=bool(row['is_closed']),
                    discount=row['discount']
                )

                receipt.items = self.get_receipt_items(UUID(row['id']))
                receipts.append(receipt)

            return receipts

    def get_closed_receipts_by_shift(self, shift_id: UUID) -> List[Receipt]:
        query = f"SELECT * FROM {self.table_name} WHERE shift_id = ? AND is_closed = 1"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(shift_id),)).fetchall()

            receipts = []
            for row in rows:
                receipt = Receipt(
                    id=UUID(row['id']),
                    customer_id=UUID(row['customer_id']) if row[
                        'customer_id'] else None,
                    cashier_id=UUID(row['cashier_id']),
                    shift_id=UUID(row['shift_id']),
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    currency=Currency(row['currency']),
                    is_closed=bool(row['is_closed']),
                    discount=row['discount']
                )

                receipt.items = self.get_receipt_items(UUID(row['id']))
                receipts.append(receipt)

            return receipts

    def delete_receipt(self, receipt_id: UUID) -> None:
        with self.get_connection() as conn:
            # First delete all items associated with this receipt
            items_query = "DELETE FROM receipt_items WHERE receipt_id = ?"
            conn.execute(items_query, (str(receipt_id),))

            # Then delete the receipt itself
            receipt_query = f"DELETE FROM {self.table_name} WHERE id = ?"
            conn.execute(receipt_query, (str(receipt_id),))

    def delete_receipt_item(self, item_id: UUID) -> None:
        with self.get_connection() as conn:
            query = "DELETE FROM receipt_items WHERE id = ?"
            conn.execute(query, (str(item_id),))

    def update_receipt_item(self, item: ReceiptItem) -> None:
        updates = {
            "quantity": item.quantity,
            "total_price": item.total_price,
            "final_price": item.final_price,
            "discount": item.discount
        }

        with self.get_connection() as conn:
            cursor = conn.cursor()
            set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
            query = f"UPDATE receipt_items SET {set_clause} WHERE id = ?"
            cursor.execute(query, (*updates.values(), str(item.id)))

    def get_receipts_by_cashier(self, cashier_id: UUID) -> List[Receipt]:
        query = f"SELECT * FROM {self.table_name} WHERE cashier_id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(cashier_id),)).fetchall()

            receipts = []
            for row in rows:
                receipt = Receipt(
                    id=UUID(row['id']),
                    customer_id=UUID(row['customer_id']) if row[
                        'customer_id'] else None,
                    cashier_id=UUID(row['cashier_id']),
                    shift_id=UUID(row['shift_id']),
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    currency=Currency(row['currency']),
                    is_closed=bool(row['is_closed']),
                    discount=row['discount']
                )

                receipt.items = self.get_receipt_items(UUID(row['id']))
                receipts.append(receipt)

            return receipts

    def get_receipts_by_customer(self, customer_id: UUID) -> List[Receipt]:
        query = f"SELECT * FROM {self.table_name} WHERE customer_id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(customer_id),)).fetchall()

            receipts = []
            for row in rows:
                receipt = Receipt(
                    id=UUID(row['id']),
                    customer_id=UUID(row['customer_id']) if row[
                        'customer_id'] else None,
                    cashier_id=UUID(row['cashier_id']),
                    shift_id=UUID(row['shift_id']),
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    currency=Currency(row['currency']),
                    is_closed=bool(row['is_closed']),
                    discount=row['discount']
                )

                receipt.items = self.get_receipt_items(UUID(row['id']))
                receipts.append(receipt)

            return receipts

    def get_all_closed_receipts(self) -> List[Receipt]:
        query = f"SELECT * FROM {self.table_name} WHERE is_closed = 1"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()

            receipts = []
            for row in rows:
                receipt = Receipt(
                    id=UUID(row['id']),
                    customer_id=UUID(row['customer_id']) if row[
                        'customer_id'] else None,
                    cashier_id=UUID(row['cashier_id']),
                    shift_id=UUID(row['shift_id']),
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    currency=Currency(row['currency']),
                    is_closed=bool(row['is_closed']),
                    discount=row['discount']
                )

                receipt.items = self.get_receipt_items(UUID(row['id']))
                receipts.append(receipt)

            return receipts

    def get_total_sales_by_shift(self, shift_id: UUID) -> Dict[Currency, float]:
        query = f"""
        SELECT currency, SUM(final_price) as total
        FROM {self.table_name}
        WHERE shift_id = ? AND is_closed = 1
        GROUP BY currency
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(shift_id),)).fetchall()

            sales: Dict[Currency, float] = {}
            for row in rows:
                sales[Currency(row['currency'])] = row['total']

            return sales

    def get_item_count_by_shift(self, shift_id: UUID) -> Dict[UUID, int]:
        query = """
        SELECT ri.product_id, SUM(ri.quantity) as total_quantity
        FROM receipt_items ri
        JOIN receipts r ON ri.receipt_id = r.id
        WHERE r.shift_id = ? AND r.is_closed = 1
        GROUP BY ri.product_id
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(shift_id),)).fetchall()

            item_counts: Dict[UUID, int] = {}
            for row in rows:
                item_counts[UUID(row['product_id'])] = row['total_quantity']

            return item_counts

    def get_receipt_count_by_shift(self, shift_id: UUID) -> int:
        query = f"""
        SELECT COUNT(*) as count
        FROM {self.table_name}
        WHERE shift_id = ? AND is_closed = 1
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute(query, (str(shift_id),)).fetchone()

            return row['count'] if row else 0

    def get_total_discount_by_shift(self, shift_id: UUID) -> float:
        query = f"""
        SELECT SUM(discount) as total_discount
        FROM {self.table_name}
        WHERE shift_id = ? AND is_closed = 1
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute(query, (str(shift_id),)).fetchone()

            return row['total_discount'] if row and row[
                'total_discount'] is not None else 0.0

    def get_all_receipts_by_shift(self, shift_id: UUID) -> List[Receipt]:
        query = f"SELECT * FROM {self.table_name} WHERE shift_id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (str(shift_id),)).fetchall()

            receipts = []
            for row in rows:
                receipt = Receipt(
                    id=UUID(row['id']),
                    customer_id=UUID(row['customer_id']) if row[
                        'customer_id'] else None,
                    cashier_id=UUID(row['cashier_id']),
                    shift_id=UUID(row['shift_id']),
                    total_price=row['total_price'],
                    final_price=row['final_price'],
                    currency=Currency(row['currency']),
                    is_closed=bool(row['is_closed']),
                    discount=row['discount']
                )

                receipt.items = self.get_receipt_items(UUID(row['id']))
                receipts.append(receipt)

            return receipts

