"""FastAPI endpoints for the ticket tracker."""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Response, status

from app import db
from app.schemas import Priority, Status, TicketCreate, TicketRead, TicketUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Mini Task/Ticket Tracker", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/tickets", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(ticket: TicketCreate) -> dict:
    return db.create_ticket(ticket)


@app.get("/tickets", response_model=list[TicketRead])
def get_tickets(
    status_filter: Annotated[Status | None, Query(alias="status")] = None,
    priority: Priority | None = None,
) -> list[dict]:
    return db.list_tickets(status=status_filter, priority=priority)


@app.patch("/tickets/{ticket_id}", response_model=TicketRead)
def patch_ticket(ticket_id: int, update: TicketUpdate) -> dict:
    ticket = db.update_ticket(ticket_id, update)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
