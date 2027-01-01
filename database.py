import sqlite3
from datetime import datetime
from pathlib import Path


class Database:

    def __init__(self):

        self.db_name = Path(__file__).with_name(
            "sentinel.db"
        )

        self.create_table()

    def create_table(self):

        with sqlite3.connect(self.db_name) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS recovery_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    message TEXT NOT NULL
                )
            """)

    def insert_log(self, message):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        with sqlite3.connect(self.db_name) as conn:

            conn.execute("""
                INSERT INTO recovery_logs
                (timestamp, message)
                VALUES (?, ?)
            """, (timestamp, message))

    def get_logs(self, limit=100):

        with sqlite3.connect(self.db_name) as conn:

            cursor = conn.execute("""
                SELECT id, timestamp, message
                FROM recovery_logs
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

            return cursor.fetchall()

    def count_logs(self):

        with sqlite3.connect(self.db_name) as conn:

            cursor = conn.execute("""
                SELECT COUNT(*) FROM recovery_logs
            """)

            return cursor.fetchone()[0]
