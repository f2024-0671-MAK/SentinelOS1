import sys
import psutil
import pyqtgraph as pg
from resource_manager import ResourceManager
from recovery_engine import RecoveryEngine
from PyQt6.QtWidgets import QTextEdit, QCheckBox
from process_manager import ProcessManager
from history_window import HistoryWindow
from PyQt6.QtWidgets import QPushButton, QMessageBox, QInputDialog
from settings_manager import SettingsManager
from settings_window import SettingsWindow
from resource_window import ResourceWindow
import subprocess

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem,
    QLineEdit, QHeaderView, QFrame,
    QAbstractItemView
)

from PyQt6.QtCore import QTimer


class SentinelOS(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("SentinelOS - System Monitor")
        self.resize(1100, 700)

        self.cpu_history = []
        self.ram_history = []
        self.manager= ProcessManager()
        self.recovery = RecoveryEngine(self.manager)
        self.resources = ResourceManager(self.manager, self.recovery)        
        self.settings_manager = SettingsManager()
        self.apply_settings()        
        self.setup_ui()

        
        psutil.cpu_percent()

        # Update dashboard every 2 seconds
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_dashboard)
        self.timer.start(2000)
        # Automatic recovery monitoring
        self.recovery_timer = QTimer(self)
        self.recovery_timer.timeout.connect(
        self.update_recovery
        )
        self.recovery_timer.start(1000)
        self.update_dashboard()

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Dashboard heading
        title = QLabel("SentinelOS | System Dashboard")
        title.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            color: #38BDF8;
        """)

                # Dashboard header
        header = QHBoxLayout()

        header.addWidget(title)
        header.addStretch()

        self.settings_btn = QPushButton(
            "Recovery Settings"
        )

        self.settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #4338CA;
            }
        """)

        self.settings_btn.clicked.connect(
            self.open_settings
        )

        header.addWidget(self.settings_btn)
                # Resource control button
        self.resource_btn = QPushButton(
            "Resource Control"
        )

        self.resource_btn.setStyleSheet("""
            QPushButton {
                background-color: #0891B2;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0E7490;
            }
        """)

        self.resource_btn.clicked.connect(
            self.open_resource_control
        )

        header.addWidget(self.resource_btn)
        layout.addLayout(header)

        # Information cards
        cards = QHBoxLayout()

        self.cpu_label = QLabel("CPU Usage: 0%")
        self.ram_label = QLabel("RAM Usage: 0%")
        self.process_label = QLabel("Processes: 0")

        for label in [
            self.cpu_label,
            self.ram_label,
            self.process_label
        ]:
            label.setStyleSheet("""
                background-color: #1E293B;
                color: #F8FAFC;
                font-size: 20px;
                font-weight: bold;
                padding: 20px;
                border-radius: 10px;
            """)

            cards.addWidget(label)

        layout.addLayout(cards)

        # Graph section
        graphs = QHBoxLayout()

        self.cpu_graph = pg.PlotWidget()
        self.ram_graph = pg.PlotWidget()

        self.cpu_graph.setBackground("#1E293B")
        self.ram_graph.setBackground("#1E293B")

        self.cpu_graph.setTitle(
            "CPU Usage (%)",
            color="#38BDF8"
        )

        self.ram_graph.setTitle(
            "RAM Usage (%)",
            color="#22C55E"
        )

        self.cpu_graph.setYRange(0, 100)
        self.ram_graph.setYRange(0, 100)

        self.cpu_graph.showGrid(x=True, y=True, alpha=0.2)
        self.ram_graph.showGrid(x=True, y=True, alpha=0.2)

        self.cpu_curve = self.cpu_graph.plot(
            pen=pg.mkPen("#38BDF8", width=3)
        )

        self.ram_curve = self.ram_graph.plot(
            pen=pg.mkPen("#22C55E", width=3)
        )

        graphs.addWidget(self.cpu_graph)
        graphs.addWidget(self.ram_graph)

        layout.addLayout(graphs, 2)

        # Search bar
        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Search processes by name or PID..."
        )

        self.search.textChanged.connect(
            self.update_process_table
        )

        layout.addWidget(self.search)
        buttons = QHBoxLayout()
        layout.addLayout(buttons)
                # Automatic recovery controls
        recovery_controls = QHBoxLayout()

        self.auto_recovery = QCheckBox(
            "Enable Auto Recovery"
        )

        self.auto_recovery.setChecked(True)

        self.auto_recovery.setStyleSheet("""
            QCheckBox {
                color: #22C55E;
                font-size: 15px;
                font-weight: bold;
                spacing: 10px;
            }
        """)

        self.crash_btn = QPushButton("Simulate Crash")

        self.crash_btn.setStyleSheet("""
            QPushButton {
                background-color: #9333EA;
                color: white;
                padding: 12px;
                border-radius: 7px;
                font-weight: bold;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #7E22CE;
            }
        """)

        recovery_controls.addWidget(self.auto_recovery)
        recovery_controls.addStretch()
        recovery_controls.addWidget(self.crash_btn)
                # CPU simulation button
        self.cpu_btn = QPushButton("Simulate High CPU")

        self.cpu_btn.setStyleSheet("""
            QPushButton {
                background-color: #DC2626;
                color: white;
                padding: 12px;
                border-radius: 7px;
                font-weight: bold;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #991B1B;
            }
        """)

        self.cpu_btn.clicked.connect(
            self.simulate_high_cpu
        )

        recovery_controls.addWidget(self.cpu_btn)

        # RAM simulation button
        self.ram_btn = QPushButton("Simulate High RAM")

        self.ram_btn.setStyleSheet("""
            QPushButton {
                background-color: #EA580C;
                color: white;
                padding: 12px;
                border-radius: 7px;
                font-weight: bold;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #9A3412;
            }
        """)

        self.ram_btn.clicked.connect(
            self.simulate_high_ram
        )

        recovery_controls.addWidget(self.ram_btn)
        layout.addLayout(recovery_controls)
        self.auto_recovery.toggled.connect(
            self.toggle_recovery
        )

        self.crash_btn.clicked.connect(
            self.simulate_crash
        )
        # process table        # Process management buttons
        buttons = QHBoxLayout()

        self.start_btn = QPushButton("Start Test Process")
        self.kill_btn = QPushButton("Terminate Process")
        self.restart_btn = QPushButton("Restart Process")
        self.priority_btn = QPushButton("Change Priority")

        self.start_btn.clicked.connect(self.start_process)
        self.kill_btn.clicked.connect(self.kill_process)
        self.restart_btn.clicked.connect(self.restart_process)
        self.priority_btn.clicked.connect(self.change_priority)

        button_list = [
            (self.start_btn, "#16A34A"),
            (self.kill_btn, "#DC2626"),
            (self.restart_btn, "#2563EB"),
            (self.priority_btn, "#D97706")
        ]

        for button, color in button_list:
            button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    padding: 12px;
                    border-radius: 7px;
                    font-weight: bold;
                    font-size: 14px;
                }}

                QPushButton:hover {{
                    background-color: #475569;
                }}
            """)

            buttons.addWidget(button)

        layout.addLayout(buttons)

        self.table = QTableWidget()
        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "PID",
            "Process Name",
            "Status",
            "RAM (MB)"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table, 3)
        # Recovery history button
        self.history_btn = QPushButton(
            "View Recovery History"
        )

        self.history_btn.setStyleSheet("""
            QPushButton {
                background-color: #0891B2;
                color: white;
                padding: 10px;
                border-radius: 7px;
                font-weight: bold;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #0E7490;
            }
        """)

        self.history_btn.clicked.connect(
            self.open_history
        )

        layout.addWidget(self.history_btn)
                # Recovery logs heading
        log_title = QLabel("Recovery Logs")

        log_title.setStyleSheet("""
            color: #38BDF8;
            font-size: 17px;
            font-weight: bold;
        """)

        layout.addWidget(log_title)

        # Recovery logs panel
        self.log_box = QTextEdit()

        self.log_box.setReadOnly(True)
        self.log_box.setMaximumHeight(130)

        self.log_box.setStyleSheet("""
            QTextEdit {
                background-color: #020617;
                color: #4ADE80;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 10px;
                font-family: monospace;
                font-size: 13px;
            }
        """)

        self.log_box.append(
            "SentinelOS recovery engine initialized."
        )

        layout.addWidget(self.log_box)
        # Application styling
        self.setStyleSheet("""
            QMainWindow {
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
                border: none;
                font-weight: bold;
            }

            QLineEdit {
                background-color: #1E293B;
                color: white;
                padding: 12px;
                border: 1px solid #334155;
                border-radius: 8px;
                font-size: 15px;
            }

            QLineEdit:focus {
                border: 1px solid #38BDF8;
            }
        """)

    def update_dashboard(self):

        # Get system information
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        processes = len(psutil.pids())

        # Update information cards
        self.cpu_label.setText(f"CPU Usage: {cpu}%")
        self.ram_label.setText(f"RAM Usage: {ram}%")
        self.process_label.setText(
            f"Processes: {processes}"
        )

        # Store graph history
        self.cpu_history.append(cpu)
        self.ram_history.append(ram)

        # Keep only latest 30 readings
        self.cpu_history = self.cpu_history[-30:]
        self.ram_history = self.ram_history[-30:]

        # Update graphs
        self.cpu_curve.setData(self.cpu_history)
        self.ram_curve.setData(self.ram_history)

        self.update_process_table()

    def update_process_table(self):

        search_text = self.search.text().lower()
        processes = []

        for process in psutil.process_iter(
            ['pid', 'name', 'status', 'memory_info']
        ):
            try:
                info = process.info

                pid = str(info['pid'])
                name = info['name'] or "Unknown"
                status = info['status'] or "Unknown"
                memory = info['memory_info']

                ram = (
                    memory.rss / (1024 * 1024)
                    if memory else 0
                )

                if (
                    search_text in name.lower()
                    or search_text in pid
                ):
                    processes.append(
                        (pid, name, status, ram)
                    )

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied
            ):
                continue

        # Sort by highest memory usage
        processes.sort(
            key=lambda p: p[3],
            reverse=True
        )

        self.table.setRowCount(len(processes))

        for row, process in enumerate(processes):

            pid, name, status, ram = process

            self.table.setItem(
                row, 0, QTableWidgetItem(pid)
            )

            self.table.setItem(
                row, 1, QTableWidgetItem(name)
            )

            self.table.setItem(
                row, 2, QTableWidgetItem(status)
            )

            self.table.setItem(
                row, 3, QTableWidgetItem(f"{ram:.2f}")
            )

    def get_selected_pid(self):

        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "Warning",
                "Please select a process first."
            )
            return None

        pid = int(self.table.item(row, 0).text())

        process = self.manager.managed.get(pid)

        if process is None or process.poll() is not None:
            QMessageBox.warning(
                self, "Restricted",
                "Select a test process started by SentinelOS."
            )
            return None

        return pid

    def start_process(self):

        try:
            pid = self.manager.start_test_process()
            self.recovery.monitor_process(pid)
            self.search.setText(str(pid))
            self.update_process_table()

            QMessageBox.information(
                self, "Process Created",
                f"Test process started with PID: {pid}"
            )

        except OSError as error:
            QMessageBox.warning(self, "Error", str(error))

    def kill_process(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        confirm = QMessageBox.question(
            self,
            "Confirm Termination",
            f"Terminate process {pid}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:

            try:
                if self.manager.terminate_process(pid):
                    self.recovery.stop_monitoring(pid)
                    self.search.clear()
                    self.update_process_table()

                    QMessageBox.information(
                        self, "Success",
                        f"Process {pid} terminated."
                    )

            except (OSError, subprocess.TimeoutExpired) as error:
                QMessageBox.warning(self, "Error", str(error))

    def restart_process(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        confirm = QMessageBox.question(
            self,
            "Confirm Restart",
            f"Restart process {pid}?"
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            new_pid = self.manager.restart_process(pid)

            if new_pid:
                self.recovery.stop_monitoring(pid)
                self.recovery.monitor_process(new_pid)
                self.search.setText(str(new_pid))
                self.update_process_table()

                QMessageBox.information(
                    self,
                    "Restart Successful",
                    f"Old PID: {pid}\nNew PID: {new_pid}"
                )

        except (OSError, subprocess.TimeoutExpired) as error:
            QMessageBox.warning(self, "Error", str(error))

    def change_priority(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        value, ok = QInputDialog.getInt(
            self,
            "Change Priority",
            "Enter Nice Value (0 to 19):",
            10, 0, 19, 1
        )

        if ok:
            try:
                if self.manager.change_priority(pid, value):

                    QMessageBox.information(
                        self,
                        "Priority Updated",
                        f"PID: {pid}\nNice Value: {value}"
                    )

            except (psutil.Error, OSError) as error:
                QMessageBox.warning(
                    self, "Permission Error", str(error)
                )
    def toggle_recovery(self, checked):

        # Remove processes that exited while disabled
        if checked:
            for pid in list(self.recovery.monitored):

                process = self.manager.managed.get(pid)

                if process is None or process.poll() is not None:
                    self.recovery.stop_monitoring(pid)

        self.recovery.enabled = checked

        if checked:

            self.recovery.add_log(
                "Automatic recovery ENABLED"
            )

        else:

            self.recovery.add_log(
                "Automatic recovery DISABLED"
            )

    def simulate_crash(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        confirm = QMessageBox.question(
            self,
            "Simulate Crash",
            f"Simulate a crash for PID {pid}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:

            process = self.manager.managed.get(pid)

            if process and process.poll() is None:

                self.recovery.add_log(
                    f"Simulating crash for PID {pid}"
                )

                process.kill()

                self.search.clear()

                if not self.recovery.enabled:
                    self.recovery.add_log(
                        "Recovery disabled. No restart scheduled."
                    )

        except OSError as error:

            QMessageBox.warning(
                self,
                "Error",
                str(error)
            )

    def update_recovery(self):
        self.resources.check_resources()

        old_pids = set(self.recovery.monitored)

        self.recovery.check_processes()

        new_pids = set(self.recovery.monitored) - old_pids

        if new_pids:

            new_pid = max(new_pids)

            self.search.setText(str(new_pid))

            self.update_process_table()

        # Display new recovery logs
        if not hasattr(self, "last_log_index"):
            self.last_log_index = 0

        logs = self.recovery.logs

        for entry in logs[self.last_log_index:]:

            self.log_box.append(entry)

        self.last_log_index = len(logs)
    def simulate_high_cpu(self):

        if not self.recovery.enabled:

            QMessageBox.warning(
                self,
                "Recovery Disabled",
                "Please enable automatic recovery."
            )
            return

        pid = self.get_selected_pid()

        if pid is None:
            return

        self.resources.simulate_cpu(pid)

        QMessageBox.information(
            self,
            "CPU Simulation",
            f"Simulating 98% CPU usage for PID {pid}.\n"
            f"CPU policy: above {self.resources.cpu_threshold}% for {self.resources.cpu_duration} seconds."
        )

    def simulate_high_ram(self):

        if not self.recovery.enabled:

            QMessageBox.warning(
                self,
                "Recovery Disabled",
                "Please enable automatic recovery."
            )
            return

        pid = self.get_selected_pid()

        if pid is None:
            return

        self.resources.simulate_ram(pid)

        QMessageBox.information(
            self,
            "RAM Simulation",
            f"Simulating 650 MiB RAM usage for PID {pid}.\n"
            f"RAM policy: above {self.resources.ram_threshold} MiB for {self.resources.ram_duration} seconds."
        )
    def open_history(self):

        self.history_window = HistoryWindow(self)
        self.history_window.exec()
    def apply_settings(self):

        settings = self.settings_manager.get_settings()

        # CPU management
        self.resources.cpu_threshold = settings[
            "cpu_threshold"
        ]

        self.resources.cpu_duration = settings[
            "cpu_duration"
        ]

        # Memory management
        self.resources.ram_threshold = settings[
            "ram_threshold"
        ]

        self.resources.ram_duration = settings[
            "ram_duration"
        ]

        # Automatic recovery
        self.recovery.restart_delay = settings[
            "restart_delay"
        ]

        self.recovery.max_restarts = settings[
            "max_restarts"
        ]

        self.recovery.restart_window = settings[
            "restart_window"
        ]

    def open_settings(self):

        window = SettingsWindow(self)

        if window.exec() == SettingsWindow.DialogCode.Accepted:

            self.apply_settings()

            self.recovery.add_log(
                "Recovery policies updated successfully"
            )

            self.recovery.add_log(
                f"CPU threshold: "
                f"{self.resources.cpu_threshold}%"
            )

            self.recovery.add_log(
                f"RAM threshold: "
                f"{self.resources.ram_threshold} MiB"
            )

            self.recovery.add_log(
                f"Restart delay: "
                f"{self.recovery.restart_delay} seconds"
            )
    def open_resource_control(self):

        if not hasattr(self, "resource_window"):

            self.resource_window = ResourceWindow(self)

        self.resource_window.show()
        self.resource_window.raise_()
        self.resource_window.activateWindow()

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SentinelOS()
    window.show()

    sys.exit(app.exec())
