
import os

from unittest.mock import Mock
from types import SimpleNamespace

import pytest

from watchdog.events import (
    FileCreatedEvent,
    FileModifiedEvent,
    FileMovedEvent,
    FileDeletedEvent,
    DirCreatedEvent
)

import app.detectors.file_monitor as fm
import app.detectors.process_monitor as pm
import app.main as main

from app.detectors.detection_engine import DetectionEngine


def test_file_monitor(tmp_path, monkeypatch):

    monkeypatch.setattr(fm, "BASE_DIR", tmp_path)
    monkeypatch.setattr(fm, "log", Mock())

    sandbox = tmp_path / "data" / "sandbox"

    sandbox.mkdir(parents=True)

    path = sandbox / "sample.txt"

    path.write_text("Hello RDRS")

    records = []

    monitor = fm.FileMonitor(records.append)

    monitor.on_any_event(
        FileCreatedEvent(str(path))
    )

    monitor.on_any_event(
        FileModifiedEvent(str(path))
    )

    renamed = sandbox / "renamed.txt"

    path.rename(renamed)

    monitor.on_any_event(
        FileMovedEvent(str(path), str(renamed))
    )

    renamed.unlink()

    monitor.on_any_event(
        FileDeletedEvent(str(renamed))
    )

    monitor.on_any_event(
        DirCreatedEvent(str(sandbox))
    )

    assert monitor.event_count == 4

    assert len(records) == 4

    assert records[3]["entropy"] is None


def test_outside_sandbox(tmp_path, monkeypatch):

    monkeypatch.setattr(fm, "BASE_DIR", tmp_path)

    monitor = fm.FileMonitor()

    monitor.on_any_event(
        FileCreatedEvent(str(tmp_path / "outside.txt"))
    )

    assert monitor.event_count == 0


def test_monitor_start(tmp_path, monkeypatch):

    monkeypatch.setattr(fm, "BASE_DIR", tmp_path)

    monkeypatch.setattr(fm, "config", {
        "monitoring": {
            "watch_directory": "data/sandbox"
        }
    })

    observer = Mock()

    monkeypatch.setattr(
        fm, "Observer", lambda: observer
    )

    result = fm.start_monitoring()

    assert result is observer

    observer.start.assert_called_once()


def test_invalid_watch_directory(tmp_path, monkeypatch):

    monkeypatch.setattr(fm, "BASE_DIR", tmp_path)

    monkeypatch.setattr(fm, "config", {
        "monitoring": {
            "watch_directory": "outside"
        }
    })

    with pytest.raises(ValueError):

        fm.start_monitoring()


def test_process_monitor():

    records = pm.get_processes()

    assert isinstance(records, list)

    assert any(
        record["pid"] == os.getpid()
        for record in records
    )


def test_protected_process(monkeypatch):

    process = Mock()

    process.oneshot.side_effect = pm.psutil.AccessDenied()

    monkeypatch.setattr(
        pm.psutil,
        "process_iter",
        lambda: [process]
    )

    assert pm.get_processes() == []


def test_main_application(monkeypatch):

    observer = Mock()

    monkeypatch.setattr(main, "init_db", Mock())

    monkeypatch.setattr(main, "log", Mock())

    monkeypatch.setattr(
        main,
        "start_monitoring",
        lambda callback: observer
    )

    monkeypatch.setattr(
        main,
        "get_processes",
        lambda: []
    )

    monkeypatch.setattr(main, "save_processes", Mock())

    monkeypatch.setattr(main, "insert_record", Mock())

    monkeypatch.setattr(
        main, "detector", DetectionEngine()
    )

    monkeypatch.setattr(main, "last_level", "NORMAL")

    monkeypatch.setattr(main, "current_cpu", 0)

    monkeypatch.setattr(
        main.psutil,
        "cpu_percent",
        lambda interval=None: 0
    )

    def stop_loop(seconds):

        raise KeyboardInterrupt

    monkeypatch.setattr(
        main,
        "time",
        SimpleNamespace(sleep=stop_loop)
    )

    main.main()

    observer.stop.assert_called_once()

    observer.join.assert_called_once()


def test_event_error_handling(monkeypatch):

    monkeypatch.setattr(main, "log", Mock())

    monkeypatch.setattr(
        main,
        "save_event",
        Mock(side_effect=RuntimeError("Test database error"))
    )

    main.handle_event({})

    main.log.bind.assert_called()
