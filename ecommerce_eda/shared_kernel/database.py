import sqlite3
from loguru import logger

class DatabaseClient:
    def __init__(self,db_path="ecommerce.db"):
        self.db_path=db_path
        
    
    def get_connection(self)->sqlite3.Connection:
        conn=sqlite3.connect(self.db_path)
        conn.row_factory=sqlite3.Row
        return conn
    
    def initialize(self):
        conn = self.get_connection()
        cursor= conn.cursor()
        # Orders Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id    TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            product_id  TEXT NOT NULL,
            quantity    INTEGER NOT NULL,
            price       TEXT NOT NULL,     -- Decimal string
            status      TEXT NOT NULL DEFAULT 'PENDING'
        );
        """)

        # Outbox Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS outbox (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id    TEXT UNIQUE NOT NULL,
            event_type  TEXT NOT NULL,
            payload     TEXT NOT NULL,     -- JSON string
            status      TEXT NOT NULL DEFAULT 'PENDING',
            created_at  TEXT NOT NULL,
            retry_count INTEGER NOT NULL DEFAULT 0,
            last_error  TEXT DEFAULT NULL
        );
        """)

        conn.commit()
        
        logger.info("DATABASE INITILIZED")