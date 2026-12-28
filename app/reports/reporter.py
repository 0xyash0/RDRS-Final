
import csv
import json
import argparse

from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import select

from app.core.config import BASE_DIR

from app.database import db

from app.database.db import (
    incidents,
    init_db
)


REPORT_DIR = BASE_DIR / "data" / "reports"


def relative_path(value):

    if not value:
        return ""

    path = Path(value)

    try:
        return str(
            path.resolve().relative_to(BASE_DIR.resolve())
        )
    except ValueError:
        return path.name


def get_incident(incident_id=None):

    query = select(incidents)

    if incident_id is not None:

        query = query.where(
            incidents.c.id == incident_id
        )

    else:

        query = query.order_by(
            incidents.c.id.desc()
        ).limit(1)

    with db.engine.connect() as connection:

        row = connection.execute(
            query
        ).mappings().first()

        return dict(row) if row else None


def generate_reports(incident_id=None):

    init_db()

    incident = get_incident(incident_id)

    if incident is None:
        raise ValueError("No incident found in database")

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    details = incident["details"] or {}

    timeline = []

    for item in details.get("timeline", []):

        event = dict(item)

        for field in ("file_path", "source_path"):

            if field in event:
                event[field] = relative_path(event[field])

        timeline.append(event)

    evidence = details.get("evidence", [])

    evidence_verified = sum(
        Path(path).is_file()
        for path in evidence
    )

    report = {
        "project": "RDRS",
        "report_type": "Security Incident Report",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "incident_id": incident["id"],
        "incident_time": incident["timestamp"],
        "threat_score": incident["score"],
        "severity": "CRITICAL",
        "status": incident["status"],
        "simulation_mode": True,
        "signals": details.get("signals", {}),
        "affected_files": [
            relative_path(path)
            for path in details.get("affected_files", [])
        ],
        "evidence_files": [
            relative_path(path)
            for path in evidence
        ],
        "evidence_files_verified": evidence_verified,
        "suspect_process": details.get("suspect_process"),
        "process_attribution": "Not verified",
        "timeline": timeline,
        "recommendations": [
            "Investigate suspicious file activity.",
            "Review affected files and associated processes.",
            "Preserve evidence for further analysis.",
            "Verify findings before taking action."
        ]
    }

    name = f"incident_{incident['id']}"

    json_path = REPORT_DIR / f"{name}.json"
    csv_path = REPORT_DIR / f"{name}.csv"

    with json_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Section", "Timestamp", "Field",
            "Value", "File", "Entropy"
        ])

        for field in (
            "incident_id",
            "incident_time",
            "threat_score",
            "severity",
            "status",
            "simulation_mode",
            "process_attribution",
            "evidence_files_verified"
        ):

            writer.writerow([
                "Incident", "", field,
                report[field], "", ""
            ])

        for signal, active in report["signals"].items():

            writer.writerow([
                "Signal", "", signal, active, "", ""
            ])

        for path in report["affected_files"]:

            writer.writerow([
                "Affected file", "", "", "", path, ""
            ])

        for path in report["evidence_files"]:

            writer.writerow([
                "Evidence", "", "", "", path, ""
            ])

        for event in report["timeline"]:

            writer.writerow([
                "Timeline",
                event.get("timestamp", ""),
                event.get("event_type", ""),
                "",
                event.get("file_path", ""),
                event.get("entropy", "")
            ])

        for recommendation in report["recommendations"]:

            writer.writerow([
                "Recommendation", "", "",
                recommendation, "", ""
            ])

    print("Incident report generated successfully!")
    print(f"Incident ID: {incident['id']}")
    print(f"Threat score: {incident['score']}/100")
    print(f"Evidence files verified: {evidence_verified}")
    print(f"JSON report: {json_path}")
    print(f"CSV report: {csv_path}")

    return json_path, csv_path


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Generate RDRS incident reports"
    )

    parser.add_argument(
        "--incident",
        type=int,
        default=None
    )

    arguments = parser.parse_args()

    generate_reports(arguments.incident)
