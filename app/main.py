
import time
from datetime import datetime, timezone
from threading import Lock

import psutil

from app.core.logger import log

from app.database.db import (
    init_db,
    save_event,
    save_processes,
    insert_record,
    scores
)

from app.detectors.file_monitor import start_monitoring
from app.detectors.process_monitor import get_processes
from app.detectors.detection_engine import DetectionEngine
from app.detectors.response import (
    generate_alert,
    create_incident
)


detector = DetectionEngine()

last_level = "NORMAL"

current_cpu = 0

lock = Lock()


def evaluate_threat(event=None):

    global last_level

    result = detector.analyze(
        event,
        cpu_percent=current_cpu
    )

    timestamp = datetime.now(timezone.utc).isoformat()

    insert_record(scores, {
        "timestamp": timestamp,
        "score": result["score"],
        "level": result["level"],
        "signals": result["signals"]
    })

    if result["level"] != last_level:

        print(
            f"[THREAT] {result['score']}/100 "
            f"- {result['level']}"
        )

        if result["level"] in ("WARNING", "CRITICAL"):
            generate_alert(result)

        if result["level"] == "CRITICAL":

            timeline = [
                item for _, item in detector.events
            ]

            create_incident(result, timeline)

        last_level = result["level"]

    return result


def handle_event(event):

    try:

        with lock:

            save_event(event)

            evaluate_threat(event)

    except Exception as error:

        log.bind(channel="errors").exception(str(error))

        print(f"[ERROR] {error}")


def main():

    global current_cpu

    init_db()

    print("=" * 50)
    print("RDRS - Ransomware Detection and Response System")
    print("=" * 50)
    print("Database: Connected")
    print("File monitoring: Active")
    print("Process monitoring: Active")
    print("Detection engine: Active")
    print("Incident response: Active")
    print("Simulation mode: ON")
    print("Press Ctrl+C to stop.")
    print("=" * 50)

    psutil.cpu_percent(interval=None)

    observer = start_monitoring(handle_event)

    log.bind(channel="system").info("RDRS started")

    try:

        while True:

            process_records = get_processes()

            save_processes(process_records)

            with lock:

                current_cpu = psutil.cpu_percent(
                    interval=None
                )

                result = evaluate_threat()

            print(
                f"[STATUS] Score: {result['score']}/100 | "
                f"Level: {result['level']} | "
                f"Processes: {len(process_records)}"
            )

            time.sleep(10)

    except KeyboardInterrupt:

        print("\nStopping RDRS...")

    finally:

        observer.stop()
        observer.join()

        log.bind(channel="system").info("RDRS stopped")


if __name__ == "__main__":
    main()
