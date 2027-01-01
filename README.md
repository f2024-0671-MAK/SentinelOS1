# SentinelOS

A desktop process monitor and automatic fault recovery tool, built with Python and PyQt6 as an Operating Systems lab project.

## Features

- **System dashboard:** live CPU usage, RAM usage, process count and graphs
- **Process manager:** search processes; view PID, CPU, RAM, nice value, user and status
- **Process control:** start, terminate, restart and reprioritise test processes
- **Automatic recovery:** restarts crashed processes after a delay, with a restart limit to prevent loops
- **Resource policies:** lowers the priority of processes with sustained high CPU, and terminates (then restarts) those with sustained high memory use
- **Resource control:** applies CPU and memory limits using systemd services and cgroups
- **History and settings:** recovery events stored in SQLite with CSV export, and configurable thresholds

Process control and recovery apply only to test processes started by SentinelOS.

## Requirements

- Linux (Resource Control needs systemd and cgroup v2)
- Python 3.10 or later

## Installation

```bash
git clone https://github.com/f2024-0671-MAK/SentinelOS1.git
cd SentinelOS1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python3 sentinel_ui.py
```

To try automatic recovery:

1. Open **Processes** and click **Start Test Process**.
2. Select the process in the table.
3. Open **Recovery** and choose **Simulate Crash**, **Simulate High CPU** or **Simulate High RAM**.
4. Watch the recovery logs.

The CPU and RAM simulations feed test values to the recovery policies. They do not create real load.

## Default Recovery Policy

| Setting | Default |
|---|---|
| CPU threshold | above 90% for 30 seconds |
| RAM threshold | above 500 MiB for 60 seconds |
| Restart delay | 5 seconds |
| Restart limit | 3 restarts in 300 seconds |

## Project Structure

| File | Purpose |
|---|---|
| `sentinel_ui.py` | Main entry point and interface |
| `main.py` | Core application and event handling |
| `process_manager.py` | Test process lifecycle and priority |
| `recovery_engine.py` | Crash detection and restarts |
| `resource_manager.py` | CPU and RAM policy checks |
| `cgroup_manager.py`, `resource_window.py` | Resource limits and their window |
| `database.py`, `history_window.py` | Recovery log storage and history |
| `settings_manager.py`, `settings_window.py` | Policy settings |
| `dashboard_stats.py`, `advanced_graphs.py` | Dashboard statistics and graphs |
| `recovery_panel.py`, `log_highlighter.py` | Recovery view and log colouring |

## Tests

```bash
python3 test_recovery.py   # crash and automatic restart
python3 test_cgroup.py     # resource limits (requires a systemd user session)
```

## Documentation

- [Project Proposal](docs/OS_Lab_Project_Proposal.pdf)
- [Project Report](docs/SentinelOS_Project_Report.pdf)
- [SE Model and Process](docs/SentinelOS_SE_Model_and_Process.docx)
