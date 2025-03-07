import sqlite3
from contextlib import contextmanager
from sqlite3 import Connection, Row
from typing import Any, Tuple, Generator, Callable


class BaseRepository:
    def __init__(self, connection_factory: Callable[[], Connection], table_name: str):
        self._connection_factory = connection_factory
        self.table_name = table_name

    @contextmanager
    def get_connection(self) -> Generator[Connection, None, None]:
        conn = self._connection_factory()
        conn.row_factory = Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _create(self, columns: Tuple[str, ...], values: Tuple[Any, ...]) -> int | None:
        placeholders = ", ".join(["?"] * len(values))
        query = f"""INSERT INTO {self.table_name} ({", ".join(columns)})
                    VALUES ({placeholders})"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, values)
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return 0

    def _read(self, record_id: str) -> Any:
        query = f"SELECT * FROM {self.table_name} WHERE id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            return cursor.execute(query, (record_id,)).fetchone()

    def _update(self, record_id: str, updates: dict[str, Any]) -> None:
        set_clause = ", ".join([f"{key} = ?" for key in updates.keys()])
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (*updates.values(), record_id))

    def _list_all(self) -> Any:
        query = f"SELECT * FROM {self.table_name}"
        with self.get_connection() as conn:
            cursor = conn.cursor()
            return cursor.execute(query).fetchall()