
import os
import time
import tempfile

from pathlib import Path


def simulate_attack():

    sandbox = Path(__file__).resolve().parent / "data" / "sandbox"

    sandbox.mkdir(parents=True, exist_ok=True)

    demo = Path(tempfile.mkdtemp(
        prefix="simulation_",
        dir=sandbox
    ))

    print("Starting safe RDRS simulation...")

    files = []

    for i in range(25):

        path = demo / f"test_{i}.txt"

        with path.open("xb") as file:
            file.write(os.urandom(20000))

        files.append(path)

        print(f"Created: {path.name}")

        time.sleep(0.12)

    time.sleep(1)

    for path in files:

        destination = path.with_suffix(".locked")

        path.rename(destination)

        print(f"Renamed: {destination.name}")

        time.sleep(0.12)

    print("Simulation completed successfully.")
    print(f"Test folder: {demo}")


if __name__ == "__main__":
    simulate_attack()
