import csv
import sqlite3

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit,
    QHeaderView, QFileDialog,
    QMessageBox, QAbstractItemView
)

from database import Database


class HistoryWindow(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.db = Database()

        self.setWindowTitle(
            "SentinelOS - Recovery History"
        )

        self.resize(950, 600)

        self.records = []

        self.setup_ui()
        self.load_history()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Recovery History")

        title.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            color: #38BDF8;
        """)

        layout.addWidget(title)

        self.total_label = QLabel("Total Records: 0")

        self.total_label.setStyleSheet("""
            font-size: 16px;
            color: #22C55E;
            font-weight: bold;
        """)

        layout.addWidget(self.total_label)

        self.search = QLineEdit()

        self.search.setPlaceholderText(
            "Search by PID, date or recovery event..."
        )

        self.search.textChanged.connect(
            self.filter_history
        )

        layout.addWidget(self.search)

        self.table = QTableWidget()

        self.table.setColumnCount(3)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Timestamp",
            "Event Description"
        ])

        self.table.setColumnWidth(0, 70)
        self.table.setColumnWidth(1, 220)

        self.table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setAlternatingRowColors(True)

        self.table.verticalHeader().setVisible(False)

        layout.addWidget(self.table)

        buttons = QHBoxLayout()

        self.refresh_btn = QPushButton("Refresh History")
        self.export_btn = QPushButton("Export to CSV")
        self.close_btn = QPushButton("Close")

        self.refresh_btn.clicked.connect(
            self.load_history
        )

        self.export_btn.clicked.connect(
            self.export_csv
        )

        self.close_btn.clicked.connect(self.close)

        buttons.addWidget(self.refresh_btn)
        buttons.addWidget(self.export_btn)
        buttons.addWidget(self.close_btn)

        layout.addLayout(buttons)

        self.setStyleSheet("""
            QDialog {
                background-color: #0F172A;
            }

            QTableWidget {
                background-color: #1E293B;
                alternate-background-color: #243247;
                color: white;
                border: none;
                gridline-color: #334155;
                font-size: 14px;
                selection-background-color: #0369A1;
            }

            QHeaderView::section {
                background-color: #334155;
                color: #38BDF8;
                padding: 10px;
                font-weight: bold;
                border: none;
            }

            QLineEdit {
                background-color: #1E293B;
                color: white;
                padding: 12px;
                border: 1px solid #334155;
                border-radius: 8px;
                font-size: 15px;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)

        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #16A34A;
            }
            QPushButton:hover {
                background-color: #15803D;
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

    def load_history(self):

        try:

            self.records = self.db.get_logs(limit=-1)

            self.filter_history()

        except sqlite3.Error as error:

            QMessageBox.warning(
                self, "Database Error", str(error)
            )

    def filter_history(self):

        keyword = self.search.text().lower()

        filtered = [
            row for row in self.records
            if keyword in " ".join(map(str, row)).lower()
        ]

        self.table.setRowCount(len(filtered))

        for row_index, record in enumerate(filtered):

            for column_index, value in enumerate(record):

                self.table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(str(value))
                )

        self.total_label.setText(
            f"Total Records: {len(self.records)}"
            f"    |    Showing: {len(filtered)}"
        )

    def export_csv(self):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Recovery History",
            "recovery_history.csv",
            "CSV Files (*.csv)"
        )

        if not filename:
            return

        try:

            with open(
                filename,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "ID",
                    "Timestamp",
                    "Event Description"
                ])

                for row in range(self.table.rowCount()):

                    values = [
                        self.table.item(row, col).text()
                        for col in range(3)
                    ]

                    writer.writerow(values)

            QMessageBox.information(
                self,
                "Export Successful",
                "Recovery history exported successfully."
            )

        except OSError as error:

            QMessageBox.warning(
                self, "Export Error", str(error)
            )


if __name__ == "__main__":

    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = HistoryWindow()
    window.show()

    sys.exit(app.exec())
