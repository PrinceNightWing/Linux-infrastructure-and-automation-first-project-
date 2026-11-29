#!/bin/bash
set -o pipefail

fail() {
    echo "ERROR: $1" >&2
    exit 2
}
DISK_THRESHOLD="${DISK_THRESHOLD:-80}"
if [[ ! "$DISK_THRESHOLD" =~ ^([1-9][0-9]?|100)$ ]]; then
    echo "ERROR: Disk threshold must be an integer between 1 and 100." >&2
    exit 2
fi
echo "=== System health Check ==="
TIMESTAMP=$(date) || fail "Unable to retrieve date."
echo "Date: $TIMESTAMP"
echo "Uptime:"
uptime || fail "Unable to retrieve system uptime."
echo "disk usage:"
df -h / || fail "Unable to retrieve disk usage."
echo "memory usage:"
free -h || fail "Unable to retrieve memeory usage."
echo "CPU usage:"
top -bn2 -d 1 | grep '%Cpu' | tail -n 1 || fail "Unable to retrieve CPU statistics."

echo "=== Disk Health Status ==="

DISK_USAGE=$(df -P / | awk 'NR==2 {gsub(/%/, "", $5); print $5}') || fail "Unable to calculate disk usage."

if [[ ! "$DISK_USAGE" =~ ^[0-9]+$ ]]; then
    fail "Invalid disk usage value."
fi

if [ "$DISK_USAGE" -ge "$DISK_THRESHOLD" ]; then
    echo "WARNING: Disk usage is ${DISK_USAGE}%!"
	exit 1
else
    echo "OK: Disk usage is ${DISK_USAGE}%."
	exit 0
fi
