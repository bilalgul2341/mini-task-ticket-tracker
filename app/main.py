"""FastAPI endpoints for the ticket tracker."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status

from app import db
from app.schemas import TicketCreate, TicketRead, TicketUpdate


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
def get_tickets() -> list[dict]:
    return db.list_tickets()


@app.patch("/tickets/{ticket_id}", response_model=TicketRead)
def patch_ticket(ticket_id: int, update: TicketUpdate) -> dict:
    ticket = db.update_ticket(ticket_id, update)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
