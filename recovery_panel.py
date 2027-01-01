import time

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QFrame
)

from PyQt6.QtCore import QTimer, Qt


class RecoveryPanel(QWidget):

    def __init__(self, dashboard):

        super().__init__()

        self.dashboard = dashboard
        self.recovery = dashboard.recovery
        self.resources = dashboard.resources

        self.setup_ui()

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_panel
        )

        self.timer.start(500)

        self.update_panel()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        cards = QHBoxLayout()
        cards.setSpacing(12)

        self.cpu = self.create_card(
            "CPU POLICY",
            "#38BDF8",
            cards
        )

        self.ram = self.create_card(
            "RAM POLICY",
            "#22C55E",
            cards
        )

        self.delay = self.create_card(
            "RESTART DELAY",
            "#A78BFA",
            cards
        )

        self.attempts = self.create_card(
            "RESTART ATTEMPTS",
            "#F59E0B",
            cards
        )

        layout.addLayout(cards)

        self.status = QLabel()

        self.status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.status)

    def create_card(self, title, color, layout):

        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 10px;
            }

            QLabel {
                border: none;
                background: transparent;
            }
        """)

        box = QVBoxLayout(card)

        heading = QLabel(title)

        heading.setStyleSheet("""
            color: #94A3B8;
            font-size: 12px;
            font-weight: bold;
        """)

        heading.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        value = QLabel("--")

        value.setStyleSheet(f"""
            color: {color};
            font-size: 18px;
            font-weight: bold;
        """)

        value.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        box.addWidget(heading)
        box.addWidget(value)

        layout.addWidget(card)

        return value

    def update_panel(self):

        self.cpu.setText(
            f"{self.resources.cpu_threshold}% / "
            f"{self.resources.cpu_duration}s"
        )

        self.ram.setText(
            f"{self.resources.ram_threshold} MiB / "
            f"{self.resources.ram_duration}s"
        )

        self.delay.setText(
            f"{self.recovery.restart_delay} seconds"
        )

        now = time.monotonic()

        monitored = self.recovery.monitored

        selected_pid = None

        row = self.dashboard.table.currentRow()

        if row >= 0:

            item = self.dashboard.table.item(row, 0)

            if item:
                selected_pid = int(item.text())

        pending = [
            (pid, data)
            for pid, data in monitored.items()
            if data["restart_at"] is not None
        ]

        if pending:

            pid, data = min(
                pending,
                key=lambda entry: entry[1]["restart_at"]
            )

        elif selected_pid in monitored:

            pid = selected_pid
            data = monitored[pid]

        elif len(monitored) == 1:

            pid, data = next(iter(monitored.items()))

        else:

            pid = None
            data = None

        if data is not None:

            count = sum(
                1 for attempt in data["attempts"]
                if now - attempt <
                self.recovery.restart_window
            )

            self.attempts.setText(
                f"{count}/{self.recovery.max_restarts}"
            )

        else:

            self.attempts.setText("--")

        if not self.recovery.enabled:

            self.set_status(
                "Automatic Recovery Disabled",
                "#EF4444",
                "#3B1820"
            )

        elif pending:

            remaining = max(
                0,
                int(data["restart_at"] - now + 0.99)
            )

            self.set_status(
                f"PID {pid} - Restarting in "
                f"{remaining} seconds",
                "#FBBF24",
                "#3B2A12"
            )

        elif monitored:

            self.set_status(
                f"Recovery Active | "
                f"Monitored Processes: {len(monitored)}",
                "#4ADE80",
                "#123329"
            )

        else:

            self.set_status(
                "Recovery Enabled | Waiting for a process",
                "#38BDF8",
                "#172B45"
            )

    def set_status(self, message, color, background):

        self.status.setText(message)

        self.status.setStyleSheet(f"""
            background-color: {background};
            color: {color};
            padding: 12px;
            border-radius: 8px;
            font-weight: bold;
            font-size: 15px;
        """)
