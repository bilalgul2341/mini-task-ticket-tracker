"""SQLite persistence for tickets."""

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.schemas import TicketCreate, TicketUpdate


def database_path() -> str:
    return os.getenv("DB_PATH", "tickets.db")


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    connection = sqlite3.connect(str(db_path or database_path()))
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path: str | Path | None = None) -> None:
    with get_connection(db_path) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            priority TEXT NOT NULL CHECK(priority IN ('low', 'medium', 'high')),
            status TEXT NOT NULL CHECK(status IN ('open', 'in_progress', 'done')),
            created_at TEXT NOT NULL
        )""")


def _ticket(row: sqlite3.Row) -> dict[str, Any]:
    return dict(row)


def create_ticket(ticket: TicketCreate, db_path: str | Path | None = None) -> dict[str, Any]:
    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO tickets (title, description, priority, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (ticket.title.strip(), ticket.description.strip(), ticket.priority, "open", created_at),
        )
        row = connection.execute("SELECT * FROM tickets WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _ticket(row)


def list_tickets(db_path: str | Path | None = None, *, status: str | None = None, priority: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM tickets WHERE 1 = 1"
    params: list[str] = []
    if status is not None:
        query += " AND status = ?"
        params.append(status)
    if priority is not None:
        query += " AND priority = ?"
        params.append(priority)
    query += " ORDER BY id DESC"
    with get_connection(db_path) as connection:
        return [_ticket(row) for row in connection.execute(query, params).fetchall()]


def update_ticket(ticket_id: int, update: TicketUpdate, db_path: str | Path | None = None) -> dict[str, Any] | None:
    fields = update.model_dump(exclude_unset=True)
    fields = {key: value for key, value in fields.items() if value is not None}
    if not fields:
        return None
    assignments = ", ".join(f"{field} = ?" for field in fields)
    values = list(fields.values()) + [ticket_id]
    with get_connection(db_path) as connection:
        cursor = connection.execute(f"UPDATE tickets SET {assignments} WHERE id = ?", values)
        if cursor.rowcount == 0:
            return None
        row = connection.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return _ticket(row)
