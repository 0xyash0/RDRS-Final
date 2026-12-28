
import time

from datetime import datetime, timezone
from unittest.mock import Mock

from sqlalchemy import create_engine, select

from app.detectors.detection_engine import DetectionEngine

import app.database.db as db
import app.detectors.response as response
import app.reports.reporter as reporter
import app.main as main


def make_event(path, event_type, entropy, source=None):

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "file_path": str(path),
        "source_path": str(source or path),
        "extension": path.suffix,
        "entropy": entropy
    }


def test_empty_detection_engine():

    detector = DetectionEngine()

    result = detector.analyze()

    assert result["score"] == 0
    assert result["level"] == "NORMAL"


def test_normal_file_activity(tmp_path):

    detector = DetectionEngine()

    event = make_event(
        tmp_path / "document.txt",
        "created",
        3.5
    )

    result = detector.analyze(event)

    assert result["level"] == "NORMAL"


def test_expired_events(tmp_path):

    detector = DetectionEngine()

    old_event = make_event(
        tmp_path / "old.txt",
        "modified",
        7.9
    )

    detector.events.append((
        time.monotonic() - detector.window - 1,
        old_event
    ))

    result = detector.analyze()

    assert result["modified_files"] == 0


def test_cpu_indicator():

    detector = DetectionEngine()

    result = detector.analyze(cpu_percent=95)

    assert result["signals"]["cpu_spike"]
    assert result["score"] == 15


def test_complete_detection_pipeline(tmp_path, monkeypatch):

    test_engine = create_engine(
        f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    )

    monkeypatch.setattr(db, "engine", test_engine)

    monkeypatch.setattr(response, "BASE_DIR", tmp_path)
    monkeypatch.setattr(reporter, "BASE_DIR", tmp_path)
    monkeypatch.setattr(reporter, "REPORT_DIR", tmp_path / "reports")

    monkeypatch.setattr(main, "detector", DetectionEngine())
    monkeypatch.setattr(main, "last_level", "NORMAL")
    monkeypatch.setattr(main, "current_cpu", 0)

    monkeypatch.setattr(main, "log", Mock())
    monkeypatch.setattr(response, "log", Mock())

    db.init_db()

    sandbox = tmp_path / "data" / "sandbox"

    sandbox.mkdir(parents=True)

    files = []

    for i in range(25):

        path = sandbox / f"test_{i}.txt"

        path.write_bytes(bytes(range(256)) * 80)

        files.append(path)

        main.handle_event(
            make_event(path, "created", 8.0)
        )

    for path in files[:10]:

        destination = path.with_suffix(".locked")

        path.rename(destination)

        main.handle_event(
            make_event(
                destination,
                "moved",
                8.0,
                source=path
            )
        )

    with test_engine.connect() as connection:

        incidents = connection.execute(
            select(db.incidents)
        ).mappings().all()

        alerts = connection.execute(
            select(db.alerts)
        ).mappings().all()

        assert len(incidents) == 1

        assert incidents[0]["score"] == 95

        assert len(alerts) >= 2

        details = incidents[0]["details"]

        assert details["simulation_mode"] is True

        assert len(details["evidence"]) > 0

        for path in details["evidence"]:
            from pathlib import Path
            assert Path(path).is_file()

    assert len(list(sandbox.iterdir())) == 25

    json_report, csv_report = reporter.generate_reports()

    assert json_report.is_file()
    assert csv_report.is_file()

    test_engine.dispose()
