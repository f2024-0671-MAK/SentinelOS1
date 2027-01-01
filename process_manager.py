import psutil
import subprocess
import sys


class ProcessManager:

    def __init__(self):
        self.managed = {}

    def start_test_process(self):
        process = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(600)"]
        )

        self.managed[process.pid] = process
        return process.pid

    def terminate_process(self, pid):
        process = self.managed.get(pid)

        if process and process.poll() is None:
            process.terminate()
            process.wait(timeout=5)
            return True

        return False

    def restart_process(self, pid):
        if self.terminate_process(pid):
            return self.start_test_process()

        return None

    def change_priority(self, pid, value):
        process = self.managed.get(pid)

        if process and process.poll() is None:
            psutil.Process(pid).nice(value)
            return True

        return False
