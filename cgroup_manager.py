import subprocess
import uuid
from pathlib import Path


class CgroupManager:

    def __init__(self):

        self.services = {}

    def run_command(self, command):

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or
                "Command execution failed"
            )

        return result.stdout.strip()

    def validate_limits(self, cpu, memory):

        if not 1 <= cpu <= 100:
            raise ValueError(
                "CPU limit must be between 1 and 100"
            )

        if not 16 <= memory <= 65536:
            raise ValueError(
                "Memory limit must be between 16 and 65536 MiB"
            )

    def create_process(self, cpu, memory):

        self.validate_limits(cpu, memory)

        name = "sentinel-" + uuid.uuid4().hex[:8]
        service = name + ".service"

        command = [
            "systemd-run",
            "--user",
            f"--unit={name}",
            f"--property=CPUQuota={cpu}%",
            f"--property=MemoryMax={memory}M",
            "/usr/bin/sleep",
            "600"
        ]

        self.run_command(command)

        self.services[service] = {
            "cpu": cpu,
            "memory": memory
        }

        return service

    def get_pid(self, service):

        self.check_service(service)

        output = self.run_command([
            "systemctl",
            "--user",
            "show",
            service,
            "--property=MainPID",
            "--value",
            "--no-pager"
        ])

        return int(output)

    def check_service(self, service):

        if service not in self.services:
            raise ValueError(
                "Unknown SentinelOS service"
            )

    def get_limits(self, service):

        self.check_service(service)

        group = self.run_command([
            "systemctl",
            "--user",
            "show",
            service,
            "--property=ControlGroup",
            "--value",
            "--no-pager"
        ])

        if not group or group == "/":
            raise RuntimeError(
                "Service cgroup is unavailable"
            )

        base = Path("/sys/fs/cgroup") / group.lstrip("/")

        if not base.is_dir():
            raise RuntimeError(
                "Service cgroup no longer exists"
            )

        cpu_file = base / "cpu.max"
        memory_file = base / "memory.max"

        if cpu_file.exists():

            cpu = cpu_file.read_text().strip()

        else:

            cpu = "CPU controller unavailable"

        if memory_file.exists():

            memory = memory_file.read_text().strip()

        else:

            memory = "Memory controller unavailable"

        return {
            "cpu": cpu,
            "memory": memory
        }

    def update_limits(self, service, cpu, memory):

        self.check_service(service)
        self.validate_limits(cpu, memory)

        self.run_command([
            "systemctl",
            "--user",
            "set-property",
            "--runtime",
            service,
            f"CPUQuota={cpu}%",
            f"MemoryMax={memory}M"
        ])

        self.services[service] = {
            "cpu": cpu,
            "memory": memory
        }

    def remove_limits(self, service):

        self.check_service(service)

        self.run_command([
            "systemctl",
            "--user",
            "set-property",
            "--runtime",
            service,
            "CPUQuota=",
            "MemoryMax=infinity"
        ])

        self.services[service] = {
            "cpu": None,
            "memory": None
        }

    def stop_process(self, service):

        self.check_service(service)

        self.run_command([
            "systemctl",
            "--user",
            "stop",
            service
        ])

        del self.services[service]
