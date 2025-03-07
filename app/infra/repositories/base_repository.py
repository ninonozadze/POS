import sqlite3
from typing import Any, Tuple, Generator, Callable
from fastapi import Request


class BaseRepository:
    def __init__(self, conn: sqlite3.Connection, table_name: str):
        self.conn = conn
        self.table_name = table_name
        self.cursor = conn.cursor()

    def _create(self, columns: Tuple[str, ...], values: Tuple[Any, ...]) -> int | None:
        placeholders = ", ".join(["?"] * len(values))
        query = f"""INSERT INTO {self.table_name} ({", ".join(columns)})
                    VALUES ({placeholders})"""
        try:
            self.cursor.execute(query, values)
        except sqlite3.IntegrityError:
            return 0
        self.conn.commit()
        return self.cursor.lastrowid

    def _read(self, record_id: str) -> Any:
        query = f"SELECT * FROM {self.table_name} WHERE id = ?"
        row = self.cursor.execute(query, (record_id,)).fetchone()
        return row

    def _update(self, record_id: str, updates: dict[str, Any]) -> None:
        set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
        self.cursor.execute(query, (*updates.values(), record_id))
        self.conn.commit()

    def _list_all(self) -> Any:
        query = f"SELECT * FROM {self.table_name}"
        rows = self.cursor.execute(query).fetchall()
        return rows

def get_db() -> Callable[[], sqlite3.Connection]:
    def create_connection() -> sqlite3.Connection:
        conn = sqlite3.connect("db.sqlite3", check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    return create_connection