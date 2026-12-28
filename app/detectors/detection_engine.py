
import time
from collections import deque
from pathlib import Path

from app.core.config import config
from app.core.scorer import calculate_score


class DetectionEngine:

    def __init__(self):

        self.events = deque()

        self.window = config["monitoring"]["time_window"]

        self.thresholds = config["thresholds"]

    def analyze(self, event=None, cpu_percent=0):

        now = time.monotonic()

        if event is not None:
            self.events.append((now, event))

        # Remove events older than the analysis window.

        while self.events:

            if now - self.events[0][0] <= self.window:
                break

            self.events.popleft()

        modified_files = set()
        renamed_files = set()
        extension_changes = set()
        entropy_samples = {}

        for _, item in self.events:

            event_type = item["event_type"]
            path = item["file_path"]

            if event_type in ("created", "modified"):
                modified_files.add(path)

            if event_type == "moved":

                source = item.get("source_path", "")

                renamed_files.add((source, path))

                if Path(source).suffix.lower() != Path(path).suffix.lower():
                    extension_changes.add((source, path))

                entropy_samples.pop(source, None)

            if event_type == "deleted":
                entropy_samples.pop(path, None)

            elif item.get("entropy") is not None:
                entropy_samples[path] = item["entropy"]

        entropy_values = list(entropy_samples.values())

        average_entropy = (
            sum(entropy_values) / len(entropy_values)
            if entropy_values else 0
        )

        high_entropy = (
            len(entropy_values) >= 3
            and average_entropy >= self.thresholds["high_entropy"]
        )

        signals = {
            "rapid_encryption": (
                len(modified_files) >=
                self.thresholds["file_modifications"]
                and high_entropy
            ),

            "mass_rename": (
                len(renamed_files) >=
                self.thresholds["mass_renames"]
            ),

            "high_entropy": high_entropy,

            "cpu_spike": (
                cpu_percent >= self.thresholds["cpu_usage"]
            ),

            "unknown_process": False
        }

        result = calculate_score(signals)

        result.update({
            "signals": signals,
            "modified_files": len(modified_files),
            "renamed_files": len(renamed_files),
            "extension_changes": len(extension_changes),
            "average_entropy": round(average_entropy, 4),
            "affected_files": sorted(
                set(entropy_samples) |
                modified_files |
                {destination for _, destination in renamed_files}
            )
        })

        return result
