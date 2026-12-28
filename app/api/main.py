
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from sqlalchemy import select, func
from pydantic import BaseModel, Field

import yaml

from app.core.config import BASE_DIR, load_config
from app.core.entropy import file_entropy

from app.database.db import (
    engine,
    init_db,
    events,
    processes,
    scores,
    alerts,
    incidents
)


app = FastAPI(
    title="RDRS Security API",
    description="Ransomware Detection and Response System",
    version="1.0.0"
)

init_db()


def get_records(table, limit=100):

    with engine.connect() as connection:

        result = connection.execute(
            select(table)
            .order_by(table.c.id.desc())
            .limit(limit)
        )

        return [dict(row) for row in result.mappings()]


def count_records(table):

    with engine.connect() as connection:

        return connection.execute(
            select(func.count()).select_from(table)
        ).scalar_one()


@app.get("/")
def dashboard():

    page = BASE_DIR / "app" / "dashboard" / "index.html"

    if page.exists():
        return FileResponse(page)

    return {"message": "RDRS API is running"}


@app.get("/health")
def health():

    return {
        "status": "online",
        "database": "connected",
        "simulation_mode": True
    }


@app.get("/status")
def system_status():

    latest = get_records(scores, 1)

    with engine.connect() as connection:

        highest = connection.execute(
            select(func.max(scores.c.score))
        ).scalar()

    current = latest[0] if latest else None

    active = False

    if current:

        timestamp = datetime.fromisoformat(
            current["timestamp"]
        )

        age = (
            datetime.now(timezone.utc) - timestamp
        ).total_seconds()

        active = 0 <= age <= 30

    return {
        "monitoring": active,
        "simulation_mode": True,
        "threat_score": current["score"] if current else 0,
        "threat_level": current["level"] if current else "NORMAL",
        "last_update": current["timestamp"] if current else None,
        "signals": current["signals"] if current else {},
        "highest_score": highest or 0,
        "total_events": count_records(events),
        "total_alerts": count_records(alerts),
        "total_incidents": count_records(incidents),
        "process_records": count_records(processes)
    }


@app.get("/events")
def file_events(limit: int = Query(100, ge=1, le=500)):

    return get_records(events, limit)


@app.get("/alerts")
def security_alerts(limit: int = Query(100, ge=1, le=500)):

    return get_records(alerts, limit)


@app.get("/processes")
def running_processes(limit: int = Query(100, ge=1, le=500)):

    return get_records(processes, limit)


@app.get("/scores")
def threat_scores(limit: int = Query(100, ge=1, le=500)):

    return get_records(scores, limit)


@app.get("/incidents")
def security_incidents(limit: int = Query(50, ge=1, le=100)):

    return get_records(incidents, limit)


@app.get("/reports")
def get_reports():

    directory = BASE_DIR / "data" / "reports"

    if not directory.exists():
        return []

    return [
        {"filename": path.name}
        for path in directory.iterdir()
        if path.is_file()
        and path.suffix in (".json", ".csv")
    ]


@app.post("/scan")
def scan_sandbox():

    sandbox = (BASE_DIR / "data" / "sandbox").resolve()

    results = []

    for path in sandbox.rglob("*"):

        if len(results) >= 200:
            break

        try:

            if not path.resolve().is_relative_to(sandbox):
                continue

            if path.is_file() and not path.is_symlink():

                results.append({
                    "file": path.name,
                    "entropy": round(
                        file_entropy(str(path)), 4
                    )
                })

        except OSError:
            continue

    return {
        "files_scanned": len(results),
        "results": results,
        "mode": "Read-only sandbox scan"
    }


class Settings(BaseModel):

    file_modifications: int = Field(ge=1, le=1000)

    mass_renames: int = Field(ge=1, le=1000)

    high_entropy: float = Field(ge=0, le=8)

    cpu_usage: float = Field(ge=0, le=100)


@app.post("/settings")
def update_settings(settings: Settings):

    configuration = load_config()

    configuration["thresholds"].update(
        settings.model_dump()
    )

    path = BASE_DIR / "config.yaml"

    temporary = path.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:

        yaml.safe_dump(
            configuration, file, sort_keys=False
        )

    temporary.replace(path)

    return {
        "message": "Settings saved",
        "restart_required": True,
        "simulation_mode": True
    }
