import sys
import psutil
from log_highlighter import LogHighlighter
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QTableWidgetItem, QHeaderView
from recovery_panel import RecoveryPanel
from advanced_graphs import AdvancedGraphs
from dashboard_stats import DashboardStats
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QTextEdit,
    QSizePolicy
)

from PyQt6.QtCore import Qt, QTimer

from main import SentinelOS


class ModernSentinel(SentinelOS):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "SentinelOS - System Management"
        )

        self.resize(1280, 800)
        self.setMinimumSize(950, 650)

        self.build_interface()
        self.advanced_graphs = AdvancedGraphs(self)
        self.advanced_graphs.update()
        self.log_highlighter = LogHighlighter(
            self.log_box.document()
        )

        self.activity_highlighter = LogHighlighter(
            self.activity_box.document()
        )

    def build_interface(self):

        # Preserve existing dashboard widgets
        self.old_interface = self.takeCentralWidget()
        self.old_interface.hide()

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)

        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()

        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)

        sidebar_layout.setContentsMargins(16, 30, 16, 20)
        sidebar_layout.setSpacing(10)

        logo = QLabel("SentinelOS")

        logo.setStyleSheet("""
            color: #38BDF8;
            font-size: 26px;
            font-weight: bold;
        """)

        sidebar_layout.addWidget(logo)

        subtitle = QLabel("SYSTEM MANAGEMENT")

        subtitle.setStyleSheet("""
            color: #64748B;
            font-size: 11px;
        """)

        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(25)

        self.nav_buttons = {}

        self.add_section(
            sidebar_layout, "OVERVIEW"
        )

        self.add_navigation(
            sidebar_layout,
            "Dashboard",
            lambda: self.switch_page(0)
        )

        self.add_navigation(
            sidebar_layout,
            "Processes",
            lambda: self.switch_page(1)
        )

        sidebar_layout.addSpacing(15)

        self.add_section(
            sidebar_layout, "MANAGEMENT"
        )

        self.add_navigation(
            sidebar_layout,
            "Recovery",
            lambda: self.switch_page(2)
        )

        self.add_navigation(
            sidebar_layout,
            "Resources",
            self.open_resource_control
        )

        self.add_navigation(
            sidebar_layout,
            "History",
            self.open_history
        )

        sidebar_layout.addSpacing(15)

        self.add_section(
            sidebar_layout, "SYSTEM"
        )

        self.add_navigation(
            sidebar_layout,
            "Settings",
            self.open_settings
        )

        sidebar_layout.addStretch()

        status = QLabel("●  Monitor running")

        status.setStyleSheet("""
            color: #22C55E;
            font-size: 14px;
            font-weight: bold;
        """)

        sidebar_layout.addWidget(status)

        version = QLabel("SentinelOS  v1.0")

        version.setStyleSheet("""
            color: #64748B;
            font-size: 12px;
        """)

        sidebar_layout.addWidget(version)

        main_layout.addWidget(sidebar)

        # Main content area
        content = QWidget()

        content_layout = QVBoxLayout(content)

        content_layout.setContentsMargins(
            25, 25, 25, 25
        )

        content_layout.setSpacing(20)

        # Header
        header = QHBoxLayout()

        self.page_title = QLabel("System Overview")

        self.page_title.setStyleSheet("""
            color: #F8FAFC;
            font-size: 28px;
            font-weight: bold;
        """)

        header.addWidget(self.page_title)
        header.addStretch()

        self.live_label = QLabel("● LIVE")

        self.live_label.setStyleSheet("""
            color: #22C55E;
            background-color: #123329;
            padding: 8px 15px;
            border-radius: 8px;
            font-weight: bold;
        """)

        header.addWidget(self.live_label)

        content_layout.addLayout(header)

        # Statistics cards
        cards = QHBoxLayout()

        cards.setSpacing(15)

        for label, color in [
            (self.cpu_label, "#38BDF8"),
            (self.ram_label, "#22C55E"),
            (self.process_label, "#A78BFA")
        ]:

            label.setStyleSheet(f"""
                background-color: #1E293B;
                color: {color};
                font-size: 20px;
                font-weight: bold;
                padding: 22px;
                border: 1px solid #334155;
                border-radius: 12px;
            """)

            label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            cards.addWidget(label)

        content_layout.addLayout(cards)

        # Navigation pages
        self.pages = QStackedWidget()

        self.pages.addWidget(
            self.create_dashboard()
        )

        self.pages.addWidget(
            self.create_process_page()
        )

        self.pages.addWidget(
            self.create_recovery_page()
        )

        content_layout.addWidget(self.pages)

        main_layout.addWidget(content, 1)

        # Global styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0F172A;
            }

            QWidget {
                color: #E2E8F0;
                font-family: Arial;
            }

            QFrame#sidebar {
                background-color: #111827;
                border-right: 1px solid #263449;
            }

            QTableWidget {
                background-color: #1E293B;
                alternate-background-color: #243247;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
                font-size: 14px;
                selection-background-color: #0369A1;
            }

            QHeaderView::section {
                background-color: #334155;
                color: #38BDF8;
                font-weight: bold;
                padding: 12px;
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

            QLineEdit:focus {
                border: 1px solid #38BDF8;
            }

            QScrollBar:vertical {
                background: #1E293B;
                width: 10px;
            }

            QScrollBar::handle:vertical {
                background: #475569;
                border-radius: 5px;
                min-height: 20px;
            }
        """)

        self.switch_page(0)

        # Update dashboard activity
        self.activity_timer = QTimer(self)

        self.activity_timer.timeout.connect(
            self.refresh_activity
        )

        self.activity_timer.start(2000)

        self.refresh_activity()

    def add_section(self, layout, text):

        label = QLabel(text)

        label.setStyleSheet("""
            color: #64748B;
            font-size: 11px;
            font-weight: bold;
            padding: 5px;
        """)

        layout.addWidget(label)

    def add_navigation(self, layout, text, function):

        button = QPushButton(text)

        button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        button.setMinimumHeight(46)

        button.clicked.connect(function)

        self.nav_buttons[text] = button

        layout.addWidget(button)

    def create_dashboard(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        self.extra_stats = DashboardStats(self.recovery)
        layout.addWidget(self.extra_stats)
        graph_layout = QHBoxLayout()

        graph_layout.setSpacing(15)

        self.cpu_graph.setMinimumHeight(200)
        self.ram_graph.setMinimumHeight(200)

        graph_layout.addWidget(self.cpu_graph)
        graph_layout.addWidget(self.ram_graph)

        layout.addLayout(graph_layout, 2)

        title = QLabel("Recent Recovery Activity")

        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #F8FAFC;
        """)

        layout.addWidget(title)

        self.activity_box = QTextEdit()

        self.activity_box.setReadOnly(True)

        self.activity_box.setStyleSheet("""
            background-color: #1E293B;
            color: #CBD5E1;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 12px;
            font-family: monospace;
            font-size: 13px;
        """)

        layout.addWidget(self.activity_box, 1)

        return page

    # Advanced process table
    def create_process_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        layout.addWidget(self.search)

        buttons = QHBoxLayout()

        buttons.addWidget(self.start_btn)
        buttons.addWidget(self.kill_btn)
        buttons.addWidget(self.restart_btn)
        buttons.addWidget(self.priority_btn)

        layout.addLayout(buttons)
                # Advanced process table
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "PID",
            "Process Name",
            "CPU %",
            "RAM (MiB)",
            "Nice Value",
            "Username",
            "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        layout.addWidget(self.table)
           
        return page

    def create_recovery_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        title = QLabel("Automatic Fault Recovery")

        title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #38BDF8;
        """)

        layout.addWidget(title)

        layout.addWidget(self.auto_recovery)
        self.recovery_panel = RecoveryPanel(self)
        layout.addWidget(self.recovery_panel)
        instructions = QLabel(
            "Start and select a managed test process "
            "from the Processes page before simulation."
        )

        instructions.setWordWrap(True)

        instructions.setStyleSheet("""
            color: #94A3B8;
            font-size: 14px;
        """)

        layout.addWidget(instructions)

        self.selected_label = QLabel(
            "Selected PID: None"
        )

        self.selected_label.setStyleSheet("""
            color: #FBBF24;
            font-size: 15px;
            font-weight: bold;
        """)

        layout.addWidget(self.selected_label)

        buttons = QHBoxLayout()

        buttons.addWidget(self.crash_btn)
        buttons.addWidget(self.cpu_btn)
        buttons.addWidget(self.ram_btn)

        layout.addLayout(buttons)

        logs_title = QLabel("Live Recovery Logs")

        logs_title.setStyleSheet("""
            color: #38BDF8;
            font-size: 18px;
            font-weight: bold;
        """)

        layout.addWidget(logs_title)

        self.log_box.setMaximumHeight(16777215)

        layout.addWidget(self.log_box, 1)

        return page

    def switch_page(self, index):

        self.pages.setCurrentIndex(index)

        titles = [
            "System Overview",
            "Process Manager",
            "Recovery Center"
        ]

        names = [
            "Dashboard",
            "Processes",
            "Recovery"
        ]

        self.page_title.setText(titles[index])

        for name, button in self.nav_buttons.items():

            if name == names[index]:

                button.setStyleSheet("""
                    QPushButton {
                        background-color: #1D4ED8;
                        color: white;
                        text-align: left;
                        padding: 12px;
                        border-radius: 8px;
                        border: none;
                        font-size: 15px;
                        font-weight: bold;
                    }
                """)

            else:

                button.setStyleSheet("""
                    QPushButton {
                        background-color: transparent;
                        color: #CBD5E1;
                        text-align: left;
                        padding: 12px;
                        border-radius: 8px;
                        border: none;
                        font-size: 15px;
                    }

                    QPushButton:hover {
                        background-color: #243247;
                        color: white;
                    }
                """)

        if index == 2:
            self.refresh_selected_pid()

    def refresh_selected_pid(self):

        row = self.table.currentRow()

        if row >= 0:

            item = self.table.item(row, 0)

            if item is not None:

                self.selected_label.setText(
                    f"Selected PID: {item.text()}"
                )

                return

        self.selected_label.setText(
            "Selected PID: None"
        )

    def refresh_activity(self):

        self.refresh_selected_pid()

        try:

            records = self.recovery.db.get_logs(limit=8)

            lines = []

            for record in records:

                event_id, timestamp, message = record

                lines.append(
                    f"[{timestamp}]  {message}"
                )

            if lines:

                self.activity_box.setPlainText(
                    "\n\n".join(lines)
                )

            else:

                self.activity_box.setPlainText(
                    "No recovery events recorded."
                )

        except Exception as error:

            self.activity_box.setPlainText(
                f"Unable to load activity: {error}"
            )

    def update_process_table(self):

        if self.table.columnCount() != 7:
            return super().update_process_table()

        if not hasattr(self, "cpu_cache"):
            self.cpu_cache = {}

        search_text = self.search.text().lower()

        processes = []
        active = set()

        # Preserve selected PID
        selected_pid = None

        row = self.table.currentRow()

        if row >= 0:

            item = self.table.item(row, 0)

            if item:
                selected_pid = item.text()

        for process in psutil.process_iter(
            ['pid', 'name', 'status',
             'memory_info', 'username',
             'nice', 'create_time']
        ):

            try:

                info = process.info

                pid = info['pid']
                name = info['name'] or "Unknown"
                status = info['status'] or "Unknown"
                username = info['username'] or "Unknown"

                priority = info['nice']

                memory = info['memory_info']

                ram = (
                    memory.rss / (1024 * 1024)
                    if memory else 0
                )

                key = (pid, info['create_time'])

                active.add(key)

                if key not in self.cpu_cache:

                    self.cpu_cache[key] = process
                    process.cpu_percent()
                    cpu = 0.0

                else:

                    cpu = self.cpu_cache[key].cpu_percent()

                if (
                    search_text in name.lower()
                    or search_text in str(pid)
                    or search_text in username.lower()
                ):

                    processes.append((
                        str(pid),
                        name,
                        cpu,
                        ram,
                        priority,
                        username,
                        status
                    ))

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):
                continue

        # Remove expired process references
        self.cpu_cache = {
            key: process
            for key, process in self.cpu_cache.items()
            if key in active
        }

        # Sort by memory consumption
        processes.sort(
            key=lambda p: p[3],
            reverse=True
        )

        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)

        self.table.setRowCount(len(processes))

        for row, process in enumerate(processes):

            pid, name, cpu, ram, priority, user, status = process

            values = [
                pid,
                name,
                f"{cpu:.1f}%",
                f"{ram:.2f}",
                str(priority),
                user,
                status.capitalize()
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                # CPU usage colours
                if column == 2:

                    if cpu >= 90:
                        item.setForeground(QColor("#EF4444"))

                    elif cpu >= 50:
                        item.setForeground(QColor("#F59E0B"))

                    else:
                        item.setForeground(QColor("#22C55E"))

                # Process state colours
                if column == 6:

                    colors = {
                        "running": "#22C55E",
                        "sleeping": "#38BDF8",
                        "stopped": "#F59E0B",
                        "zombie": "#EF4444"
                    }

                    item.setForeground(
                        QColor(colors.get(status, "#CBD5E1"))
                    )

                self.table.setItem(row, column, item)

            if pid == selected_pid:

                self.table.setCurrentCell(row, 0)
                self.table.selectRow(row)
    def update_process_table(self):

        if self.table.columnCount() != 7:
            return super().update_process_table()

        if not hasattr(self, "cpu_cache"):
            self.cpu_cache = {}

        search_text = self.search.text().lower()

        processes = []
        active = set()

        # Preserve selected PID
        selected_pid = None

        row = self.table.currentRow()

        if row >= 0:

            item = self.table.item(row, 0)

            if item:
                selected_pid = item.text()

        for process in psutil.process_iter(
            ['pid', 'name', 'status',
             'memory_info', 'username',
             'nice', 'create_time']
        ):

            try:

                info = process.info

                pid = info['pid']
                name = info['name'] or "Unknown"
                status = info['status'] or "Unknown"
                username = info['username'] or "Unknown"

                priority = info['nice']

                memory = info['memory_info']

                ram = (
                    memory.rss / (1024 * 1024)
                    if memory else 0
                )

                key = (pid, info['create_time'])

                active.add(key)

                if key not in self.cpu_cache:

                    self.cpu_cache[key] = process
                    process.cpu_percent()
                    cpu = 0.0

                else:

                    cpu = self.cpu_cache[key].cpu_percent()

                if (
                    search_text in name.lower()
                    or search_text in str(pid)
                    or search_text in username.lower()
                ):

                    processes.append((
                        str(pid),
                        name,
                        cpu,
                        ram,
                        priority,
                        username,
                        status
                    ))

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):
                continue

        # Remove expired process references
        self.cpu_cache = {
            key: process
            for key, process in self.cpu_cache.items()
            if key in active
        }

        # Sort by memory consumption
        processes.sort(
            key=lambda p: p[3],
            reverse=True
        )

        self.table.clearSelection()
        self.table.setCurrentCell(-1, -1)

        self.table.setRowCount(len(processes))

        for row, process in enumerate(processes):

            pid, name, cpu, ram, priority, user, status = process

            values = [
                pid,
                name,
                f"{cpu:.1f}%",
                f"{ram:.2f}",
                str(priority),
                user,
                status.capitalize()
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                # CPU usage colours
                if column == 2:

                    if cpu >= 90:
                        item.setForeground(QColor("#EF4444"))

                    elif cpu >= 50:
                        item.setForeground(QColor("#F59E0B"))

                    else:
                        item.setForeground(QColor("#22C55E"))

                # Process state colours
                if column == 6:

                    colors = {
                        "running": "#22C55E",
                        "sleeping": "#38BDF8",
                        "stopped": "#F59E0B",
                        "zombie": "#EF4444"
                    }

                    item.setForeground(
                        QColor(colors.get(status, "#CBD5E1"))
                    )

                self.table.setItem(row, column, item)

            if pid == selected_pid:

                self.table.setCurrentCell(row, 0)
                self.table.selectRow(row)
    def update_dashboard(self):

        super().update_dashboard()

        if hasattr(self, "advanced_graphs"):

            self.advanced_graphs.update()

if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setStyle("Fusion")

    window = ModernSentinel()

    window.showMaximized()

    sys.exit(app.exec())
