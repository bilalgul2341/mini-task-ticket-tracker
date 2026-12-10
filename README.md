# Mini Task/Ticket Tracker

A small task tracker combining FastAPI, SQLite, Pydantic, Streamlit, and pytest. The API stores tickets persistently in SQLite; the Streamlit page creates tickets, displays them, and advances each ticket through `open → in_progress → done` (completed tickets can be reopened).

## Requirements

- Python 3.10+
- pip

## Install

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
Copy-Item .env.example .env  # PowerShell; optional, defaults work without it
```

The `.env` file is optional. Set `DB_PATH` to change the SQLite file and `API_URL` to point the UI at another API URL. `.env` and database files are ignored by Git.

## Run the API

```bash
uvicorn app.main:app --reload
```

Visit <http://127.0.0.1:8000/docs> for interactive API documentation. The API initializes the SQLite table on startup.

## Run the Streamlit UI

In a second terminal with the virtual environment activated:

```bash
streamlit run ui/streamlit_app.py
```

## Run tests

```bash
pytest -v
```

Tests use a fresh SQLite database inside `tmp_path`, so they never read or write the local `tickets.db`. They verify create/list/update behavior, invalid Pydantic input, missing-ticket `404`, health output, and filters.

## API overview

- `GET /health` — health check
- `POST /tickets` — create a ticket (`title`, optional `description`, optional `priority`)
- `GET /tickets` — list tickets; optional `status` and `priority` query filters
- `PATCH /tickets/{ticket_id}` — update `status` and/or `priority`; unknown IDs return `404`

Title is required and nonblank. Allowed priorities are `low`, `medium`, `high`; allowed statuses are `open`, `in_progress`, `done`. Invalid inputs return `422`.

## Two-minute demo outline

1. Start the API, open `/docs`, and show `/health` plus create/list/update endpoints.
2. Start Streamlit, create a ticket, then advance its status twice.
3. Run `pytest -v` and show the isolated database tests passing.
4. Explain that ticket fields are bound as SQL parameters, while dynamic update column names come only from the validated Pydantic model.
