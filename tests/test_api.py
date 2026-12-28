
import copy

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from datetime import datetime, timezone

import app.database.db as db


@pytest.fixture
def client(tmp_path, monkeypatch):

    test_engine = create_engine(
        f"sqlite:///{(tmp_path / 'api_test.db').as_posix()}"
    )

    monkeypatch.setattr(db, "engine", test_engine)

    db.init_db()

    import app.api.main as api

    monkeypatch.setattr(api, "engine", test_engine)
    monkeypatch.setattr(api, "BASE_DIR", tmp_path)

    configuration = {
        "thresholds": {}
    }

    monkeypatch.setattr(
        api,
        "load_config",
        lambda: copy.deepcopy(configuration)
    )

    yield TestClient(api.app)

    test_engine.dispose()


def test_health(client):

    result = client.get("/health")

    assert result.status_code == 200
    assert result.json()["status"] == "online"


def test_dashboard_fallback(client):

    result = client.get("/")

    assert result.status_code == 200


def test_dashboard_file(client, tmp_path):

    directory = tmp_path / "app" / "dashboard"

    directory.mkdir(parents=True)

    (directory / "index.html").write_text(
        "<h1>RDRS Test Dashboard</h1>"
    )

    response = client.get("/")

    assert "RDRS Test Dashboard" in response.text


def test_status(client):

    result = client.get("/status")

    assert result.status_code == 200
    assert result.json()["simulation_mode"] is True


def test_active_status(client):

    db.insert_record(db.scores, {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "score": 95,
        "level": "CRITICAL",
        "signals": {"mass_rename": True}
    })

    result = client.get("/status").json()

    assert result["monitoring"] is True
    assert result["threat_score"] == 95
    assert result["highest_score"] == 95


@pytest.mark.parametrize("endpoint", [
    "/events",
    "/alerts",
    "/processes",
    "/scores",
    "/incidents",
    "/reports"
])
def test_data_endpoints(client, endpoint):

    response = client.get(endpoint)

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_invalid_limit(client):

    response = client.get("/events?limit=0")

    assert response.status_code == 422


def test_reports_directory(client, tmp_path):

    directory = tmp_path / "data" / "reports"

    directory.mkdir(parents=True)

    (directory / "incident_1.json").write_text("{}")

    response = client.get("/reports")

    assert response.json() == [
        {"filename": "incident_1.json"}
    ]


def test_scan(client, tmp_path):

    sandbox = tmp_path / "data" / "sandbox"

    sandbox.mkdir(parents=True)

    (sandbox / "test.txt").write_text("Hello RDRS")

    result = client.post("/scan")

    assert result.status_code == 200
    assert result.json()["files_scanned"] == 1


def test_settings(client, tmp_path):

    response = client.post("/settings", json={
        "file_modifications": 20,
        "mass_renames": 10,
        "high_entropy": 7.5,
        "cpu_usage": 80
    })

    assert response.status_code == 200

    assert response.json()["restart_required"] is True

    assert (tmp_path / "config.yaml").exists()


def test_invalid_settings(client):

    response = client.post("/settings", json={
        "file_modifications": -1,
        "mass_renames": 10,
        "high_entropy": 15,
        "cpu_usage": 80
    })

    assert response.status_code == 422
