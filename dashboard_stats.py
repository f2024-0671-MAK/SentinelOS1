import time
import psutil
import sqlite3

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QFrame
)

from PyQt6.QtCore import QTimer, Qt


class DashboardStats(QWidget):

    def __init__(self, recovery):

        super().__init__()

        self.recovery = recovery

        self.setup_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(2000)

        self.update_stats()

    def setup_ui(self):

        layout = QHBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        self.uptime = self.create_card(
            "SYSTEM UPTIME",
            "#38BDF8",
            layout
        )

        self.disk = self.create_card(
            "DISK USAGE",
            "#F59E0B",
            layout
        )

        self.monitored = self.create_card(
            "MONITORED",
            "#A78BFA",
            layout
        )

        self.recoveries = self.create_card(
            "TOTAL RECOVERIES",
            "#22C55E",
            layout
        )

    def create_card(self, title, color, layout):

        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 12px;
            }

            QLabel {
                border: none;
                background: transparent;
            }
        """)

        card_layout = QVBoxLayout(card)

        card_layout.setContentsMargins(
            12, 12, 12, 12
        )

        heading = QLabel(title)

        heading.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        heading.setStyleSheet("""
            color: #94A3B8;
            font-size: 12px;
            font-weight: bold;
        """)

        value = QLabel("0")

        value.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        value.setStyleSheet(f"""
            color: {color};
            font-size: 22px;
            font-weight: bold;
        """)

        card_layout.addWidget(heading)
        card_layout.addWidget(value)

        layout.addWidget(card)

        return value

    def update_stats(self):

        # System uptime
        seconds = int(
            time.time() - psutil.boot_time()
        )

        days = seconds // 86400
        hours = (seconds % 86400) // 3600
        minutes = (seconds % 3600) // 60

        self.uptime.setText(
            f"{days}d {hours:02}h {minutes:02}m"
        )

        # Root filesystem usage
        disk = psutil.disk_usage("/")

        self.disk.setText(
            f"{disk.percent:.1f}%"
        )

        # Monitored processes
        count = len(self.recovery.monitored)

        self.monitored.setText(str(count))

        # Recorded automatic restarts
        try:

            with sqlite3.connect(
                self.recovery.db.db_name,
                timeout=0.2
            ) as conn:

                cursor = conn.execute("""
                    SELECT COUNT(*)
                    FROM recovery_logs
                    WHERE message LIKE 'RESTARTED -%'
                """)

                total = cursor.fetchone()[0]

            self.recoveries.setText(str(total))

        except sqlite3.Error:

            self.recoveries.setText("N/A")

