import os
import psycopg2
from contextlib import contextmanager

class DatabaseManager:
    def __init__(self):
        self.connection_params = {
            'host': os.getenv('DATABASE_HOST'),
            'database': os.getenv('DATABASE_DB'),
            'user': os.getenv('DATABASE_USER'),
            'password': os.getenv('DATABASE_PASSWORD'),
            'port': int(os.getenv('DATABASE_PORT', 5432))
        }
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS journal_entries (
                        id VARCHAR(50) PRIMARY KEY,
                        amount DECIMAL(15,2) NOT NULL,
                        account VARCHAR(20) NOT NULL,
                        status VARCHAR(20) DEFAULT 'pending',
                        rpa_job_id VARCHAR(100),
                        created_at TIMESTAMP,
                        updated_at TIMESTAMP
                    )
                """)
                conn.commit()
    
    @contextmanager
    def get_connection(self):
        """Get database connection with context manager"""
        conn = psycopg2.connect(**self.connection_params)
        try:
            yield conn
        finally:
            conn.close()
    
    def insert_entry(self, entry_data: dict):
        """Insert new journal entry"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO journal_entries (id, amount, account, status, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                """, (entry_data["id"], entry_data["amount"], entry_data["account"], 
                      entry_data["status"], entry_data["created_at"]))
                conn.commit()
    
    def get_pending_entries(self):
        """Get all pending journal entries"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM journal_entries WHERE status = 'pending'")
                return cursor.fetchall()