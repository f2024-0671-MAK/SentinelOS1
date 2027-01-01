import sys
import subprocess

from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton,
    QSpinBox, QFormLayout, QGroupBox,
    QMessageBox, QTextEdit
)

from cgroup_manager import CgroupManager


class ResourceWindow(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.manager = CgroupManager()
        self.service = None

        self.setWindowTitle(
            "SentinelOS - Resource Control"
        )

        self.resize(650, 550)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Resource Control Manager")

        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #38BDF8;
        """)

        layout.addWidget(title)

        self.status = QLabel("Status: No active process")

        self.status.setStyleSheet("""
            color: #F59E0B;
            font-size: 16px;
            font-weight: bold;
        """)

        layout.addWidget(self.status)

        # Resource configuration
        group = QGroupBox("Resource Restrictions")

        form = QFormLayout(group)

        self.cpu_limit = QSpinBox()
        self.cpu_limit.setRange(1, 100)
        self.cpu_limit.setValue(50)
        self.cpu_limit.setSuffix(" %")

        self.memory_limit = QSpinBox()
        self.memory_limit.setRange(16, 65536)
        self.memory_limit.setValue(256)
        self.memory_limit.setSuffix(" MiB")

        form.addRow(
            "CPU Limit (one core)",
            self.cpu_limit
        )

        form.addRow(
            "Memory Limit",
            self.memory_limit
        )

        layout.addWidget(group)

        # Control buttons
        self.start_btn = QPushButton(
            "Start Restricted Process"
        )

        self.update_btn = QPushButton("Update Limits")

        self.remove_btn = QPushButton("Remove Limits")

        self.stop_btn = QPushButton("Stop Process")

        self.refresh_btn = QPushButton("Refresh Status")

        self.start_btn.clicked.connect(
            self.start_process
        )

        self.update_btn.clicked.connect(
            self.update_limits
        )

        self.remove_btn.clicked.connect(
            self.remove_limits
        )

        self.stop_btn.clicked.connect(
            self.stop_process
        )

        self.refresh_btn.clicked.connect(
            self.refresh_status
        )

        buttons = QHBoxLayout()

        buttons.addWidget(self.update_btn)
        buttons.addWidget(self.remove_btn)
        buttons.addWidget(self.stop_btn)

        layout.addWidget(self.start_btn)
        layout.addLayout(buttons)
        layout.addWidget(self.refresh_btn)

        # Activity logs
        log_title = QLabel("Resource Activity Logs")

        log_title.setStyleSheet("""
            color: #38BDF8;
            font-size: 17px;
            font-weight: bold;
        """)

        layout.addWidget(log_title)

        self.logs = QTextEdit()
        self.logs.setReadOnly(True)

        layout.addWidget(self.logs)

        self.logs.append(
            "Linux cgroup resource manager initialized."
        )

        # Dark theme
        self.setStyleSheet("""
            QDialog {
                background-color: #0F172A;
            }

            QLabel {
                color: white;
                font-size: 14px;
            }

            QGroupBox {
                background-color: #1E293B;
                color: #38BDF8;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 20px;
                margin-top: 15px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
            }

            QSpinBox {
                background-color: #0F172A;
                color: #22C55E;
                border: 1px solid #475569;
                padding: 8px;
                font-size: 15px;
                border-radius: 5px;
            }

            QPushButton {
                color: white;
                padding: 12px;
                border-radius: 7px;
                font-size: 14px;
                font-weight: bold;
            }

            QTextEdit {
                background-color: #020617;
                color: #4ADE80;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 10px;
                font-family: monospace;
            }
        """)

        colors = [
            (self.start_btn, "#16A34A"),
            (self.update_btn, "#2563EB"),
            (self.remove_btn, "#D97706"),
            (self.stop_btn, "#DC2626"),
            (self.refresh_btn, "#0891B2")
        ]

        for button, color in colors:

            button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                }}

                QPushButton:hover {{
                    background-color: #475569;
                }}

                QPushButton:disabled {{
                    background-color: #334155;
                    color: #94A3B8;
                }}
            """)

        self.set_active(False)

    def set_active(self, active):

        self.start_btn.setEnabled(not active)
        self.update_btn.setEnabled(active)
        self.remove_btn.setEnabled(active)
        self.stop_btn.setEnabled(active)
        self.refresh_btn.setEnabled(active)

    def show_error(self, error):

        self.logs.append(f"ERROR: {error}")

        QMessageBox.warning(
            self,
            "Resource Manager Error",
            str(error)
        )

    def start_process(self):

        try:

            cpu = self.cpu_limit.value()
            memory = self.memory_limit.value()

            self.service = self.manager.create_process(
                cpu, memory
            )

            self.set_active(True)

            self.logs.append(
                f"Service created: {self.service}"
            )

            self.logs.append(
                f"CPU: {cpu}% | RAM: {memory} MiB"
            )

            self.refresh_status()

        except (
            RuntimeError, OSError,
            ValueError, subprocess.TimeoutExpired
        ) as error:

            self.show_error(error)

    def update_limits(self):

        if not self.service:
            return

        try:

            cpu = self.cpu_limit.value()
            memory = self.memory_limit.value()

            self.manager.update_limits(
                self.service,
                cpu,
                memory
            )

            self.logs.append(
                "Resource limits updated successfully."
            )

            self.refresh_status()

        except (
            RuntimeError, OSError,
            ValueError, subprocess.TimeoutExpired
        ) as error:

            self.show_error(error)

    def remove_limits(self):

        if not self.service:
            return

        try:

            self.manager.remove_limits(self.service)

            self.logs.append(
                "Limit removal command completed."
            )

            self.refresh_status()

        except (
            RuntimeError, OSError,
            ValueError, subprocess.TimeoutExpired
        ) as error:

            self.show_error(error)

    def refresh_status(self):

        if not self.service:
            return

        try:

            pid = self.manager.get_pid(self.service)

            if pid == 0:

                self.status.setText(
                    "Status: Process inactive"
                )

                self.service = None
                self.set_active(False)
                return

            limits = self.manager.get_limits(
                self.service
            )

            self.status.setText(
                f"Status: Running | PID: {pid}"
            )

            self.status.setStyleSheet("""
                color: #22C55E;
                font-size: 16px;
                font-weight: bold;
            """)

            self.logs.append(
                f"Process ID: {pid}"
            )

            self.logs.append(
                f"Kernel CPU limit: {limits['cpu']}"
            )

            self.logs.append(
                f"Kernel memory limit: {limits['memory']}"
            )

            self.logs.append("-" * 40)

        except (
            RuntimeError, OSError,
            ValueError, subprocess.TimeoutExpired
        ) as error:

            self.show_error(error)

    def stop_process(self):

        if not self.service:
            return

        try:

            self.manager.stop_process(self.service)

            self.logs.append(
                "Restricted process stopped successfully."
            )

            self.service = None

            self.status.setText(
                "Status: No active process"
            )

            self.status.setStyleSheet("""
                color: #F59E0B;
                font-size: 16px;
                font-weight: bold;
            """)

            self.set_active(False)

        except (
            RuntimeError, OSError,
            ValueError, subprocess.TimeoutExpired
        ) as error:

            self.show_error(error)

    def closeEvent(self, event):

        if self.service:
            self.stop_process()

        if self.service:
            event.ignore()
        else:
            event.accept()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = ResourceWindow()
    window.show()

    sys.exit(app.exec())
