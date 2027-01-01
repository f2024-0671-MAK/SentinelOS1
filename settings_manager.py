import sqlite3
from pathlib import Path


class SettingsManager:

    def __init__(self):

        self.db_name = Path(__file__).with_name(
            "sentinel.db"
        )

        self.defaults = {
            "cpu_threshold": 90,
            "cpu_duration": 30,
            "ram_threshold": 500,
            "ram_duration": 60,
            "restart_delay": 5,
            "max_restarts": 3,
            "restart_window": 300
        }

        self.create_table()

    def create_table(self):

        with sqlite3.connect(self.db_name) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value INTEGER NOT NULL
                )
            """)

            for key, value in self.defaults.items():

                conn.execute("""
                    INSERT OR IGNORE INTO settings
                    (key, value)
                    VALUES (?, ?)
                """, (key, value))

    def get_settings(self):

        with sqlite3.connect(self.db_name) as conn:

            cursor = conn.execute("""
                SELECT key, value FROM settings
            """)

            return dict(cursor.fetchall())

    def save_settings(self, settings):

        for key, value in settings.items():

            if key not in self.defaults:
                raise ValueError("Unknown setting")

            if type(value) is not int or value <= 0:
                raise ValueError("Enter a positive integer")

            if key == "cpu_threshold" and value > 100:
                raise ValueError("CPU threshold cannot exceed 100")

        with sqlite3.connect(self.db_name) as conn:

            for key, value in settings.items():

                conn.execute("""
                    UPDATE settings
                    SET value = ?
                    WHERE key = ?
                """, (value, key))

    def restore_defaults(self):

        self.save_settings(self.defaults)
