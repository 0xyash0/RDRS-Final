
from datetime import datetime, timezone
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from app.core.config import BASE_DIR, config
from app.core.entropy import file_entropy
from app.core.logger import log


class FileMonitor(FileSystemEventHandler):

    def __init__(self, callback=None):
        self.event_count = 0
        self.callback = callback
        self.sandbox = (
            BASE_DIR / "data" / "sandbox"
        ).resolve()

    def on_any_event(self, event):

        if event.is_directory:
            return

        if event.event_type not in (
            "created", "modified", "deleted", "moved"
        ):
            return

        path = Path(
            event.dest_path
            if event.event_type == "moved"
            else event.src_path
        )

        if not path.resolve().is_relative_to(self.sandbox):
            return

        entropy = None

        if event.event_type != "deleted":
            try:
                if path.is_file():
                    entropy = round(file_entropy(str(path)), 4)
            except OSError:
                pass

        event_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event.event_type,
            "file_path": str(path),
            "source_path": str(event.src_path),
            "extension": path.suffix.lower(),
            "entropy": entropy
        }

        self.event_count += 1

        print(
            f"[{self.event_count}] "
            f"{event.event_type.upper()} | "
            f"{path.name} | Entropy: {entropy}",
            flush=True
        )

        log.bind(channel="events").info(event_data)

        if self.callback:
            self.callback(event_data)


def start_monitoring(callback=None):

    watch_path = (
        BASE_DIR / config["monitoring"]["watch_directory"]
    ).resolve()

    sandbox = (BASE_DIR / "data" / "sandbox").resolve()

    if watch_path != sandbox:
        raise ValueError("Monitoring is restricted to data/sandbox")

    watch_path.mkdir(parents=True, exist_ok=True)

    handler = FileMonitor(callback)

    observer = Observer()

    observer.schedule(
        handler,
        str(watch_path),
        recursive=True
    )

    observer.start()

    return observer
