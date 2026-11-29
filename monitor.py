import os
import sys
import shutil
from datetime import datetime

# Handle monitoring failures
def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(2)

def get_threshold(name):
    try:
        value = int(os.getenv(name, "80"))
        if not 1 <= value <= 100:
            raise ValueError

        return value

    except ValueError:
        print(
            f"ERROR: {name} must be an integer between 1 and 100.",
            file=sys.stderr
        )
        sys.exit(2)
# Monitoring configuration
DISK_THRESHOLD = get_threshold("DISK_THRESHOLD")
MEMORY_THRESHOLD = get_threshold("MEMORY_THRESHOLD")

# Track warnings without interrupting resource checks
warning = False

print("=== Python System Health Check ===")
print(f"Date: {datetime.now()}")

# Retrieve disk information safely
try:
    disk = shutil.disk_usage("/")
except OSError:
    fail("Unable to retrieve disk usage.")

# Validate disk information
if disk is None or disk.total <= 0:
    fail("Invalid disk usage data.")
if disk.used < 0 or disk.used > disk.total:
    fail("Invalid disk usage values.")

total_gib = disk.total / (1024 ** 3)
used_percent = (disk.used / disk.total) * 100

print(f"Total disk space: {total_gib:.2f} GiB")
print(f"Disk usage: {used_percent:.1f}%")

if used_percent >= DISK_THRESHOLD:
    print("WARNING: Disk usage is high!")
    warning = True
else:
    print("OK: Disk usage is normal.")
print("\n=== Memory Health Check ===")

# Retrieve memory information safely
memory = {}

try:
  with open("/proc/meminfo", "r") as file:
    for line in file:
        key, value = line.split(":", 1)
        memory[key] = int(value.strip().split()[0])
except OSError:
    fail("Unable to retrieve memory information.")
except (ValueError, IndexError):
    fail("Malformed memory information.")

# Validate required memory fields
if "MemTotal" not in memory or "MemAvailable" not in memory:
    fail("Missing required memory information.")

total = memory["MemTotal"]
available = memory["MemAvailable"]

# Validate memory values
if total <= 0 or available < 0 or available > total:
    fail("Invalid memory values.")

memory_used_percent = ((total - available) / total) * 100

print(f"Memory usage: {memory_used_percent:.1f}%")

if memory_used_percent >= MEMORY_THRESHOLD:
    print("WARNING: Memory usage is high!")
    warning = True
else:
    print("OK: Memory usage is normal.")

# Return the overall monitoring status
if warning:
    sys.exit(1)
else:
    sys.exit(0)
