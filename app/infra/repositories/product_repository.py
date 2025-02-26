import sqlite3
from typing import Any, Dict, List
from uuid import UUID

from app.domain.models.product import Product


class ProductRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create_table(self) -> None:
        query = """ 
        CREATE TABLE IF NOT EXISTS products (
            id TEXT NOT NULL PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
        """
        self.conn.execute(query)
        self.conn.commit()

    def create(self, product: Product) -> None:
        cursor = self.conn.cursor()
        query = "INSERT INTO products (id, name, price) VALUES (?, ?, ?)"
        cursor.execute(query, (product.id, product.name, product.price))
        self.conn.commit()

    def read(self, uuid: UUID) -> Product:
        cursor = self.conn.cursor()
        query = "SELECT * FROM products WHERE id = ?"
        row = cursor.execute(query, (uuid,)).fetchone()
        if not row:
            raise ValueError(f"Product with uuid<{uuid}> does not exist.")
        else:
            return Product(**row)

    def update(self, uuid: UUID, **updates: Dict[str, Any]) -> bool:
        cursor = self.conn.cursor()

        if not updates:
            return False
        allowed_fields = {"name", "price"}
        fields_to_update = {
            key: value for key, value in updates.items() if key in allowed_fields
        }

        if not fields_to_update:
            return False

        set_clause = ", ".join(f"{key} = ?" for key in fields_to_update.keys())
        values = list(fields_to_update.values()) + [uuid]

        query = f"UPDATE products SET {set_clause} WHERE id = ?"

        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def list(self) -> List[Product]:
        cursor = self.conn.cursor()
        rows = cursor.execute("SELECT * FROM products").fetchall()
        result: List[Product] = []
        for row in rows:
            result.append(Product(**row))
        return result
