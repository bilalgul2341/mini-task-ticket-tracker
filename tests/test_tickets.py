"""HTTP-level tests use an isolated SQLite file per test."""

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    database = tmp_path / "test_tickets.db"
    monkeypatch.setattr(db, "database_path", lambda: str(database))
    db.init_db(database)
    with TestClient(app) as test_client:
        yield test_client


def test_create_and_list_tickets(client):
    created = client.post("/tickets", json={"title": "Fix login", "description": "Investigate", "priority": "high"})
    assert created.status_code == 201
    assert created.json()["status"] == "open"
    assert len(client.get("/tickets").json()) == 1


def test_update_ticket_status_and_priority(client):
    ticket_id = client.post("/tickets", json={"title": "Ship feature"}).json()["id"]
    response = client.patch(f"/tickets/{ticket_id}", json={"status": "in_progress", "priority": "low"})
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    assert response.json()["priority"] == "low"


@pytest.mark.parametrize("payload", [
    {"title": "   "},
    {"title": "Valid", "priority": "urgent"},
    {"title": "Valid", "status": "blocked"},
])
def test_invalid_ticket_payload_returns_422(client, payload):
    assert client.post("/tickets", json=payload).status_code == 422


def test_update_missing_ticket_returns_404(client):
    response = client.patch("/tickets/999", json={"status": "done"})
    assert response.status_code == 404


def test_filters_tickets(client):
    client.post("/tickets", json={"title": "A", "priority": "high"})
    ticket_id = client.post("/tickets", json={"title": "B"}).json()["id"]
    client.patch(f"/tickets/{ticket_id}", json={"status": "done"})
    assert len(client.get("/tickets?priority=high").json()) == 1
    assert len(client.get("/tickets?status=done").json()) == 1


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}
