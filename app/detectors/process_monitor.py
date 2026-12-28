
from datetime import datetime, timezone

import psutil


def get_processes():
    """Collect information about running processes."""

    records = []

    timestamp = datetime.now(timezone.utc).isoformat()

    for process in psutil.process_iter():

        try:
            with process.oneshot():

                memory = process.memory_info()

                try:
                    io = process.io_counters()
                    write_bytes = io.write_bytes
                except (psutil.Error, AttributeError):
                    write_bytes = None

                try:
                    executable = process.exe()
                except psutil.Error:
                    executable = None

                records.append({
                    "timestamp": timestamp,
                    "pid": process.pid,
                    "ppid": process.ppid(),
                    "name": process.name(),
                    "cpu_percent": process.cpu_percent(
                        interval=None
                    ),
                    "memory_mb": round(
                        memory.rss / (1024 * 1024), 2
                    ),
                    "write_bytes": write_bytes,
                    "executable": executable
                })

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return records
