import time

from process_manager import ProcessManager
from recovery_engine import RecoveryEngine


manager = ProcessManager()
recovery = RecoveryEngine(manager)

print("=" * 50)
print("     SENTINELOS - RECOVERY TEST")
print("=" * 50)

try:
    # Create a test process
    pid = manager.start_test_process()

    print(f"\nTest process started: PID {pid}")

    # Enable monitoring
    recovery.monitor_process(pid)

    print("\nProcess is running normally...")

    time.sleep(3)

    # Simulate an unexpected crash
    print("\nSimulating process crash...")

    process = manager.managed[pid]
    process.kill()
    process.wait()

    print(f"Process {pid} has crashed.\n")

    # Check for automatic recovery
    deadline = time.monotonic() + 15

    while time.monotonic() < deadline:

        recovery.check_processes()

        new_pids = [
            p for p in recovery.monitored
            if p != pid
        ]

        if new_pids:

            new_pid = new_pids[0]

            if manager.managed[new_pid].poll() is None:

                print("\n" + "=" * 50)
                print("AUTOMATIC RECOVERY SUCCESSFUL!")
                print(f"Previous PID: {pid}")
                print(f"New PID: {new_pid}")
                print("Status: Running")
                print("=" * 50)

                break

        time.sleep(1)

    else:
        print("Recovery test failed or timed out.")

finally:
    # Clean up test processes
    for test_pid in list(manager.managed):
        manager.terminate_process(test_pid)

    print("\nTest completed. Resources cleaned up.")
