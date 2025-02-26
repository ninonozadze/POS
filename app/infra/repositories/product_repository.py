import sqlite3


class ProductRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create_table(self, conn: sqlite3.Connection):
        query = """ 
        CREATE TABLE IF NOT EXISTS products (
            uuid TEXT NOT NULL PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
        )
        """
        self.conn.execute(query)
        self.conn.commit()
