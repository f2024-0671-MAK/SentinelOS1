import time
from collections import deque
from datetime import datetime
from database import Database
import sqlite3

class RecoveryEngine:

    def __init__(self, manager):

        self.manager = manager

        self.enabled = True

        # Recovery policies
        self.restart_delay = 5
        self.max_restarts = 3
        self.restart_window = 300

        self.monitored = {}
        self.logs = []
        self.db = Database()
    def add_log(self, message):

        timestamp = datetime.now().strftime("%H:%M:%S")

        entry = f"[{timestamp}] {message}"

        self.logs.append(entry)

        print(entry)

        # Save event in SQLite database
        try:
            self.db.insert_log(message)

        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def monitor_process(self, pid):

        process = self.manager.managed.get(pid)

        if process is None or process.poll() is not None:
            return False

        if pid in self.monitored:
            return True

        self.monitored[pid] = {
            "attempts": deque(),
            "restart_at": None
        }

        self.add_log(f"Monitoring started for PID {pid}")

        return True

    def stop_monitoring(self, pid):

        if pid in self.monitored:

            del self.monitored[pid]

            self.add_log(
                f"Monitoring stopped for PID {pid}"
            )

    def check_processes(self):

        if not self.enabled:
            return

        now = time.monotonic()

        for pid, data in list(self.monitored.items()):

            process = self.manager.managed.get(pid)

            if process is None:
                self.stop_monitoring(pid)
                continue

            status = process.poll()

            # Process is still running
            if status is None:
                continue

            # Process completed normally
            if status == 0:
                self.add_log(
                    f"PID {pid} completed normally"
                )
                self.stop_monitoring(pid)
                continue

            # Remove old restart attempts
            attempts = data["attempts"]

            while attempts and (
                now - attempts[0] >= self.restart_window
            ):
                attempts.popleft()

            # Prevent infinite restart loops
            if len(attempts) >= self.max_restarts:

                self.add_log(
                    f"Restart limit reached for PID {pid}"
                )

                self.stop_monitoring(pid)
                continue

            # Detect unexpected termination
            if data["restart_at"] is None:

                self.add_log(
                    f"CRASH DETECTED - PID {pid}"
                )

                data["restart_at"] = (
                    now + self.restart_delay
                )

                self.add_log(
                    f"Restart scheduled in "
                    f"{self.restart_delay} seconds"
                )

                continue

            # Wait without freezing the GUI
            if now < data["restart_at"]:
                continue

            attempts.append(now)

            try:
                new_pid = self.manager.start_test_process()

            except OSError as error:

                self.add_log(
                    f"Restart failed: {error}"
                )

                data["restart_at"] = (
                    now + self.restart_delay
                )

                continue

            del self.monitored[pid]

            data["restart_at"] = None

            self.monitored[new_pid] = data

            self.add_log(
                f"RESTARTED - Old PID: {pid} "
                f"New PID: {new_pid}"
            )

            self.add_log(
                f"Restart attempts: "
                f"{len(attempts)}/{self.max_restarts}"
            )
