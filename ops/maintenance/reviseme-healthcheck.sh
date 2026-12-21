#!/bin/sh
set -eu

# Lightweight local signals only; systemd records a failed probe in the journal.
/usr/bin/curl --fail --silent --show-error --max-time 5 \
  http://127.0.0.1:8081/health/ready --output /dev/null
/usr/bin/systemctl is-active --quiet reviseme-scheduler.service

disk_used=$(/usr/bin/df -P / | /usr/bin/awk 'NR == 2 {gsub("%", "", $5); print $5}')
if [ -z "$disk_used" ] || [ "$disk_used" -ge 85 ]; then
  echo 'ReviseMe host disk threshold reached or measurement failed' >&2
  exit 1
fi

memory_percent=$(/usr/bin/awk '
  /^MemTotal:/ { total=$2 }
  /^MemAvailable:/ { available=$2 }
  END { if (total > 0) printf "%d", (100 * (total-available) / total); else exit 1 }
' /proc/meminfo)
if [ "$memory_percent" -ge 80 ]; then
  echo 'ReviseMe host memory threshold reached' >&2
  exit 1
fi
