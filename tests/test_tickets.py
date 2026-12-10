"""API and persistence tests use an isolated SQLite file per test."""

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app import db
from app.main import create_ticket, get_tickets, patch_ticket
from app.schemas import TicketCreate, TicketUpdate


@pytest.fixture
def database(tmp_path, monkeypatch):
    path = tmp_path / "test_tickets.db"
    monkeypatch.setattr(db, "database_path", lambda: str(path))
    db.init_db(path)
    return path


def test_create_and_list_tickets(database):
    created = create_ticket(TicketCreate(title="Fix login", description="Investigate", priority="high"))
    assert created["status"] == "open"
    assert created["priority"] == "high"
    assert len(get_tickets()) == 1


def test_update_ticket_status_and_priority(database):
    ticket_id = db.create_ticket(TicketCreate(title="Ship feature"))["id"]
    updated = patch_ticket(ticket_id, TicketUpdate(status="in_progress", priority="low"))
    assert updated["status"] == "in_progress"
    assert updated["priority"] == "low"


@pytest.mark.parametrize("payload", [
    {"title": ""},
    {"title": "   "},
    {"title": "Valid", "priority": "urgent"},
])
def test_invalid_input_fails_pydantic_validation(payload):
    with pytest.raises(ValidationError):
        TicketCreate.model_validate(payload)


def test_invalid_status_fails_pydantic_validation():
    with pytest.raises(ValidationError):
        TicketUpdate.model_validate({"status": "blocked"})


def test_update_missing_ticket_returns_404(database):
    with pytest.raises(HTTPException) as error:
        patch_ticket(999, TicketUpdate(status="done"))
    assert error.value.status_code == 404


def test_filters_tickets(database):
    db.create_ticket(TicketCreate(title="A", priority="high"))
    second = db.create_ticket(TicketCreate(title="B"))
    db.update_ticket(second["id"], TicketUpdate(status="done"))
    assert len(db.list_tickets(priority="high")) == 1
    assert len(db.list_tickets(status="done")) == 1


def test_health_response():
    from app.main import health
    assert health() == {"status": "ok"}
