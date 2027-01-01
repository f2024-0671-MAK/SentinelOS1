import psutil
import time


class ResourceManager:

    def __init__(self, manager, recovery):

        self.manager = manager
        self.recovery = recovery

        # CPU recovery policy
        self.cpu_threshold = 90
        self.cpu_duration = 30

        # Memory recovery policy
        self.ram_threshold = 500
        self.ram_duration = 60

        # Store process statistics
        self.tracked = {}
        self.cpu_simulations = {}
        self.ram_simulations = {}
    def simulate_cpu(self, pid):

        self.cpu_simulations[pid] = time.monotonic() + 40

        self.recovery.add_log(
            f"SIMULATION: PID {pid} CPU set to 98% "
            f"for 40 seconds"
        )

    def simulate_ram(self, pid):

        self.ram_simulations[pid] = time.monotonic() + 70

        self.recovery.add_log(
            f"SIMULATION: PID {pid} RAM set to 650 MiB "
            f"for 70 seconds"
        )

    def check_resources(self):

        if not self.recovery.enabled:
            self.tracked.clear()
            return

        now = time.monotonic()

        # Remove inactive processes
        for pid in list(self.tracked):

            if pid not in self.recovery.monitored:
                del self.tracked[pid]

        for pid in list(self.recovery.monitored):

            managed = self.manager.managed.get(pid)

            if managed is None or managed.poll() is not None:
                self.tracked.pop(pid, None)
                continue

            try:

                if pid not in self.tracked:

                    process = psutil.Process(pid)

                    # Initialize CPU measurement
                    process.cpu_percent()

                    self.tracked[pid] = {
                        "process": process,
                        "cpu_since": None,
                        "ram_since": None,
                        "cpu_action": False,
                        "ram_action": False
                    }

                    continue

                data = self.tracked[pid]
                process = data["process"]

                cpu = process.cpu_percent()

                ram = (
                    process.memory_info().rss
                    / (1024 * 1024)
                )
                                # CPU simulation
                if pid in self.cpu_simulations:

                    if now < self.cpu_simulations[pid]:
                        cpu = 98.0

                    else:
                        del self.cpu_simulations[pid]

                        self.recovery.add_log(
                            f"CPU simulation ended: PID {pid}"
                        )

                # RAM simulation
                if pid in self.ram_simulations:

                    if now < self.ram_simulations[pid]:
                        ram = 650.0

                    else:
                        del self.ram_simulations[pid]

                        self.recovery.add_log(
                            f"RAM simulation ended: PID {pid}"
                        )

                # CPU fault detection
                if cpu > self.cpu_threshold:

                    if data["cpu_since"] is None:

                        data["cpu_since"] = now

                        self.recovery.add_log(
                            f"High CPU detected: "
                            f"PID {pid} - {cpu:.1f}%"
                        )

                    elapsed = now - data["cpu_since"]

                    if (
                        elapsed >= self.cpu_duration
                        and not data["cpu_action"]
                    ):

                        current_priority = process.nice()

                        if current_priority < 10:

                            process.nice(10)

                            self.recovery.add_log(
                                f"CPU RECOVERY: PID {pid} "
                                f"priority reduced to nice 10"
                            )

                        else:

                            self.recovery.add_log(
                                f"PID {pid} already has "
                                f"low scheduling priority"
                            )

                        data["cpu_action"] = True

                else:

                    data["cpu_since"] = None
                    data["cpu_action"] = False

                # RAM fault detection
                if ram > self.ram_threshold:

                    if data["ram_since"] is None:

                        data["ram_since"] = now

                        self.recovery.add_log(
                            f"High RAM detected: "
                            f"PID {pid} - {ram:.2f} MiB"
                        )

                    elapsed = now - data["ram_since"]

                    if (
                        elapsed >= self.ram_duration
                        and not data["ram_action"]
                    ):

                        self.recovery.add_log(
                            f"RAM RECOVERY: PID {pid} "
                            f"exceeded memory threshold"
                        )

                        managed.terminate()

                        data["ram_action"] = True

                else:

                    data["ram_since"] = None

            except psutil.NoSuchProcess:

                self.tracked.pop(pid, None)

            except (psutil.AccessDenied, OSError) as error:

                self.recovery.add_log(
                    f"Resource monitoring error: {error}"
                )

                self.tracked.pop(pid, None)
