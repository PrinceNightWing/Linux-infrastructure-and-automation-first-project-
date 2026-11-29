# Linux Infrastructure & Automation
## Project Overview

This project is a Linux system monitoring tool built using Bash and Python. Its main purpose is to perform system health checks, monitor resource usage, record monitoring history, and automate recurring tasks using Cron.

## Why I Built This Project

I created this project to strengthen my understanding of Linux, Python, and Bash scripting while studying Linux administration at Santa Monica College (SMC). I learned useful Linux commands in class, but wanted to go beyond what I was learning and gain more hands-on experience by building something myself instead of just doing assignments.

Throughout this project, I use AI as a learning assistant, not just to help generate code, but to understand what each command does, why it matters, how it works, and how to verify the results. My goal is to understand the system I'm building rather than simply copying and pasting commands.

## System Architecture

```mermaid
flowchart TD
    A[Linux System - WSL] --> B[Bash - monitor.sh]
    A --> C[Python - monitor.py]

    B --> D[Uptime, Disk, Memory and CPU]
    D --> E[Terminal Output]

    F[Cron Scheduler] --> B
    E -->|Scheduled redirection| G[Local Health Log]

    C --> H[Disk and Memory Checks]
    H --> I[Validation and Thresholds]
    I --> J[Terminal Output and Exit Codes]

    K[Automated Tests] -.-> C
```

## Key Features

| Feature | Description |
|---|---|
| System health monitoring | Reports uptime, CPU, disk and memory statistics. |
| Configurable thresholds | Allows resource warning thresholds to be customized through environment variables. |
| Error handling | Detects collection failures and invalid monitoring data. |
| Exit status codes | Distinguishes normal operation, warnings and errors. |
| Scheduled monitoring | Supports recurring system checks using cron. |
| Logging | Stores scheduled monitoring output in local log files. |
| Automated testing | Includes eight Python tests covering normal operation, warnings, failures and threshold boundaries. |

## Technologies Used

- Linux (Ubuntu / WSL) — Development environment
- Bash — System health monitoring
- Python 3 — Resource monitoring and error handling
- Cron — Scheduled task automation
- unittest — Automated testing and simulated failures
- Git and GitHub — Version control

## Installation and Usage

### Prerequisites

- Linux environment (Ubuntu or WSL)
- Python 3
- Bash
- Git

### Clone the Repository

```bash
git clone https://github.com/PrinceNightWing/Linux-infrastructure-and-automation-first-project-.git
cd Linux-infrastructure-and-automation-first-project-
```

### Run the Bash Monitor

```bash
bash monitor.sh
```

### Run the Python Monitor

```bash
python3 monitor.py
```

### Check the Exit Status

```bash
echo $?
```
## Configuration and Exit Codes

The Python monitor uses an 80% default warning threshold for disk and memory usage. Thresholds can be customized using environment variables.

```bash
DISK_THRESHOLD=75 MEMORY_THRESHOLD=85 python3 monitor.py
```

Threshold values must be integers between 1 and 100.

### Python Exit Codes

| Exit Code | Status | Description |
|---|---|---|
| 0 | OK | Resource usage is below configured thresholds. |
| 1 | WARNING | One or more resource thresholds have been reached or exceeded. |
| 2 | ERROR | Invalid configuration or monitoring failure. |
## Cron Automation and Logging

The Bash monitor can be scheduled to run automatically
every five minutes using cron.

Open the user crontab:

```bash
crontab -e
```

Add the following scheduled task:

```cron
*/5 * * * * /bin/bash /absolute/path/monitor.sh >> /absolute/path/health.log 2>&1
```

Replace `/absolute/path/` with the actual project directory.

The `>>` operator appends monitoring output to the log
file, while `2>&1` redirects standard error to the same file.

### Verify Scheduled Monitoring

```bash
crontab -l
service cron status
tail -n 20 health.log
```

Scheduled execution was verified in Ubuntu (WSL)
using five consecutive monitoring records at
five-minute intervals.

Log files are excluded from version control.

## Automated Testing

The Python monitor includes eight automated tests using
Python's unittest framework and simulated system conditions.

### Run the Test Suite

```bash
python3 -m unittest -v
```

### Test Coverage

| Test | Purpose |
|---|---|
| Healthy system | Verifies normal operation. |
| Invalid disk threshold | Rejects invalid configuration. |
| Disk warning | Detects high disk usage. |
| Memory warning | Detects high memory usage. |
| Disk collection failure | Handles unavailable disk information. |
| Memory collection failure | Handles unavailable memory information. |
| Error priority | Ensures errors take priority over warnings. |
| Disk threshold boundary | Verifies behavior below, at, and above the threshold. |

All eight tests passed during local verification.

Mocking allows resource warnings and collection failures
to be tested without changing actual system resources.

## Known Limitations

- Bash and Python calculate disk usage differently,
  which may produce different warning results near
  configured thresholds.
- Automated tests currently focus on the Python monitor.
- Monitoring logs do not currently have automatic rotation.
- Scheduled monitoring depends on the Linux environment
  and cron service remaining active.
- The project does not currently send external
  notifications when warnings or errors occur.

## Future Improvements

- Standardize disk usage calculations and threshold
  validation across Bash and Python.
- Improve Bash error handling and automated testing.
- Implement automatic log rotation.
- Add notifications for resource warnings and
  monitoring failures.
- Integrate automated testing with GitHub Actions.
- Expand monitoring to remote Linux servers.
