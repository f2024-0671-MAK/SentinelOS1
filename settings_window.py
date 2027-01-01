import sys
import sqlite3

from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton,
    QSpinBox, QFormLayout, QGroupBox,
    QMessageBox
)

from settings_manager import SettingsManager


class SettingsWindow(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.manager = SettingsManager()

        self.setWindowTitle(
            "SentinelOS - Recovery Policies"
        )

        self.resize(600, 550)

        self.fields = {}

        self.setup_ui()
        self.load_settings()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("Recovery Policy Settings")

        title.setStyleSheet("""
            color: #38BDF8;
            font-size: 24px;
            font-weight: bold;
        """)

        layout.addWidget(title)

        # CPU settings
        cpu_group = QGroupBox("CPU Management")

        cpu_layout = QFormLayout(cpu_group)

        self.add_field(
            cpu_layout,
            "CPU Threshold (%)",
            "cpu_threshold",
            1, 100
        )

        self.add_field(
            cpu_layout,
            "Violation Duration (seconds)",
            "cpu_duration",
            1, 3600
        )

        layout.addWidget(cpu_group)

        # RAM settings
        ram_group = QGroupBox("Memory Management")

        ram_layout = QFormLayout(ram_group)

        self.add_field(
            ram_layout,
            "RAM Threshold (MiB)",
            "ram_threshold",
            1, 1048576
        )

        self.add_field(
            ram_layout,
            "Violation Duration (seconds)",
            "ram_duration",
            1, 3600
        )

        layout.addWidget(ram_group)

        # Recovery settings
        recovery_group = QGroupBox(
            "Automatic Recovery"
        )

        recovery_layout = QFormLayout(recovery_group)

        self.add_field(
            recovery_layout,
            "Restart Delay (seconds)",
            "restart_delay",
            1, 600
        )

        self.add_field(
            recovery_layout,
            "Maximum Restart Attempts",
            "max_restarts",
            1, 100
        )

        self.add_field(
            recovery_layout,
            "Restart Window (seconds)",
            "restart_window",
            1, 86400
        )

        layout.addWidget(recovery_group)

        # Buttons
        buttons = QHBoxLayout()

        self.save_btn = QPushButton("Save Settings")
        self.reset_btn = QPushButton("Restore Defaults")
        self.close_btn = QPushButton("Close")

        self.save_btn.clicked.connect(self.save_settings)
        self.reset_btn.clicked.connect(self.restore_defaults)
        self.close_btn.clicked.connect(self.reject)

        buttons.addWidget(self.save_btn)
        buttons.addWidget(self.reset_btn)
        buttons.addWidget(self.close_btn)

        layout.addLayout(buttons)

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
                margin-top: 15px;
                padding: 15px;
                font-size: 16px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }

            QSpinBox {
                background-color: #0F172A;
                color: #22C55E;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 7px;
                font-size: 15px;
                min-width: 100px;
            }

            QSpinBox:focus {
                border: 1px solid #38BDF8;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                padding: 12px;
                border-radius: 7px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)

        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #16A34A;
            }
            QPushButton:hover {
                background-color: #15803D;
            }
        """)

        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #D97706;
            }
            QPushButton:hover {
                background-color: #B45309;
            }
        """)

        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC2626;
            }
            QPushButton:hover {
                background-color: #B91C1C;
            }
        """)

    def add_field(self, layout, label, key, minimum, maximum):

        field = QSpinBox()

        field.setRange(minimum, maximum)

        self.fields[key] = field

        layout.addRow(label, field)

    def load_settings(self):

        settings = self.manager.get_settings()

        for key, field in self.fields.items():

            field.setValue(settings[key])

    def save_settings(self):

        settings = {}

        for key, field in self.fields.items():

            settings[key] = field.value()

        try:

            self.manager.save_settings(settings)

            QMessageBox.information(
                self,
                "Success",
                "Recovery policies saved successfully."
            )

            self.accept()

        except (ValueError, sqlite3.Error) as error:

            QMessageBox.warning(
                self,
                "Settings Error",
                str(error)
            )

    def restore_defaults(self):

        confirm = QMessageBox.question(
            self,
            "Restore Defaults",
            "Load default recovery settings?"
        )

        if confirm == QMessageBox.StandardButton.Yes:

            for key, field in self.fields.items():

                field.setValue(
                    self.manager.defaults[key]
                )

            QMessageBox.information(
                self,
                "Defaults Loaded",
                "Click Save Settings to apply defaults."
            )


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SettingsWindow()
    window.show()

    sys.exit(app.exec())
