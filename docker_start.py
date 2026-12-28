import signal
import subprocess
import sys
import time

from app.database.db import init_db


stopping = False


def stop_handler(signum, frame):
    global stopping
    stopping = True


def main():
    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)

    init_db()

    processes = []
    exit_code = 0

    try:
        print("Starting RDRS monitoring engine...")

        processes.append(
            subprocess.Popen([
                sys.executable,
                "-u",
                "-m",
                "app.main"
            ])
        )

        print("Starting RDRS Security API...")

        processes.append(
            subprocess.Popen([
                sys.executable,
                "-m",
                "uvicorn",
                "app.api.main:app",
                "--host",
                "0.0.0.0",
                "--port",
                "8000"
            ])
        )

        while not stopping:
            if any(p.poll() is not None for p in processes):
                print("An RDRS service has stopped.")
                exit_code = 1
                break

            time.sleep(1)

    finally:
        print("Stopping RDRS services...")

        for process in processes:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)

        for process in processes:
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    return exit_code


if __name__ == "__main__":
    sys.exit(main())