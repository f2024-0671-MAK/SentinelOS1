from cgroup_manager import CgroupManager


manager = CgroupManager()

print("=" * 50)
print("SENTINELOS - CGROUP RESOURCE TEST")
print("=" * 50)

service = manager.create_process(50, 256)

try:

    print("\nService:", service)

    print("PID:", manager.get_pid(service))

    print("\nInitial resource limits:")

    print(manager.get_limits(service))

    print("\nUpdating CPU to 30% and RAM to 128 MiB")

    manager.update_limits(service, 30, 128)

    print(manager.get_limits(service))

    print("\nRemoving resource restrictions...")

    manager.remove_limits(service)

    print(manager.run_command([
        "systemctl", "--user", "show", service, "--no-pager",
        "-p", "CPUQuotaPerSecUSec", "-p", "MemoryMax", "-p", "MainPID"
    ]))
    print(manager.get_limits(service))

finally:

    manager.stop_process(service)

    print("\nTest process stopped successfully.")
