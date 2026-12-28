
import shutil
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.core.config import BASE_DIR, config
from app.core.logger import log

from app.database.db import (
    insert_record,
    alerts,
    incidents
)


def generate_alert(result):

    timestamp = datetime.now(timezone.utc).isoformat()

    message = (
        f"Suspicious activity detected. "
        f"Threat score: {result['score']}/100"
    )

    insert_record(alerts, {
        "timestamp": timestamp,
        "level": result["level"],
        "message": message,
        "score": result["score"]
    })

    log.bind(channel="alerts").warning(message)

    print(f"[ALERT] {result['level']} - {message}")


def create_incident(result, timeline):

    timestamp = datetime.now(timezone.utc).isoformat()

    sandbox = (BASE_DIR / "data" / "sandbox").resolve()

    quarantine = (
        BASE_DIR / config["response"]["quarantine_directory"]
    ).resolve()

    expected = (BASE_DIR / "data" / "quarantine").resolve()

    if quarantine != expected:
        raise ValueError("Invalid quarantine directory")

    folder = quarantine / uuid4().hex

    folder.mkdir(parents=True, exist_ok=False)

    evidence = []

    for file_path in result["affected_files"]:

        source = Path(file_path)

        try:
            resolved = source.resolve()

            if not resolved.is_relative_to(sandbox):
                continue

            if source.is_symlink() or not resolved.is_file():
                continue

            destination = (
                folder / resolved.relative_to(sandbox)
            )

            destination.parent.mkdir(
                parents=True, exist_ok=True
            )

            shutil.copy2(resolved, destination)

            evidence.append(str(destination))

        except OSError as error:

            log.bind(channel="errors").error(str(error))

    details = {
        "signals": result["signals"],
        "affected_files": result["affected_files"],
        "evidence": evidence,
        "timeline": timeline,
        "suspect_process": None,
        "process_attribution": "Not verified",
        "simulation_mode": True,
        "process_termination": "Not performed",
        "recommendation": "Investigate the suspicious activity."
    }

    incident_id = insert_record(incidents, {
        "timestamp": timestamp,
        "score": result["score"],
        "status": "OPEN",
        "details": details
    })

    log.bind(channel="audit").warning(
        f"Incident {incident_id} recorded. "
        f"Evidence copied: {len(evidence)} files."
    )

    print(f"[INCIDENT] Incident #{incident_id} created")

    print(f"[RESPONSE] {len(evidence)} evidence files copied")

    return incident_id
