# Real-Time Pair Programming Prototype

This repository contains a lightweight FastAPI backend that powers a real-time collaborative coding room with mocked AI autocomplete suggestions.

## Project Layout

- `backend/` – FastAPI application code.
  - `app/main.py` – application entrypoint.
  - `app/api/routers/` – REST endpoints.
  - `app/services/` – business logic and in-memory collaboration layer.
  - `app/core/` – configuration and database utilities.
  - `app/models/` & `app/schemas/` – ORM entities and Pydantic schemas.

### Services

- **Backend API service** – FastAPI app exposed by Uvicorn (`app.main:app`).
- **Database service** – Postgres (via Docker compose or a local Postgres install).

## Prerequisites

- Python 3.11+
- Postgres installed locally (no Docker required)

## Getting Started

1. **Install and start Postgres locally**

   ```bash
   # macOS example with Homebrew
   brew install postgresql@15
   brew services start postgresql@15

   # create the database and matching credentials
   psql postgres -c "CREATE USER pair_user WITH PASSWORD 'pair_pass';"
   psql postgres -c "CREATE DATABASE pair_programming OWNER pair_user;"
   ```

2. **Create a virtual environment**
   ```bash
   cd /Users/pranavahuja/Documents/Builds/Tredence/backend
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**

   Use the same credentials you created in step 1:

   ```bash
   export DATABASE_URL=postgresql+asyncpg://pair_user:pair_pass@localhost:5432/pair_programming
   ```

5. **Run the API**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://127.0.0.1:8000`.

## API Overview

- `POST /api/rooms/` → create a fresh room `{ "roomId": "abcd1234" }`
- `GET /api/rooms/{roomId}` → fetch current code snapshot for a room
- `POST /api/autocomplete/` → get mocked autocomplete suggestion
- `WS /ws/{roomId}` → real-time collaboration channel

Websocket payloads use a simple JSON protocol:

- Client update: `{ "type": "update", "code": "<latest text>" }`
- Server broadcasts: `{ "type": "update", "code": "<latest text>" }`
- Initial sync: `{ "type": "init", "code": "<current text>" }`

## Beginner Step-by-Step (macOS, no Docker)

This is a from-scratch walkthrough assuming you are new to Python.

- **1. Create and activate a virtual environment**

  ```bash
  cd /Users/pranavahuja/Documents/Builds/Tredence/backend
  python3 -m venv .venv
  source .venv/bin/activate

  # if your shell has aliased python to the system binary, clear it:
  unalias python 2>/dev/null || true
  ```

- **2. Install backend dependencies**

  ```bash
  pip install -r requirements.txt
  ```

- **3. Install and start Postgres locally**

  ```bash
  brew install postgresql@15
  brew services start postgresql@15

  # create a user + database
  psql postgres -c "CREATE USER pair_user WITH PASSWORD 'pair_pass';"
  psql postgres -c "CREATE DATABASE pair_programming OWNER pair_user;"
  ```

- **4. Point the app at your database**

  ```bash
  export DATABASE_URL=postgresql+asyncpg://pair_user:pair_pass@localhost:5432/pair_programming
  ```

- **5. Start the FastAPI server**

  ```bash
  python -m uvicorn app.main:app --reload
  ```

  Keep this terminal running. Open `http://127.0.0.1:8000/docs` in your browser to see the interactive API docs.

- **6. Create a room**

  In a new terminal (venv still active) or using the `/docs` page:

  ```bash
  curl -X POST http://127.0.0.1:8000/api/rooms/
  # -> { "roomId": "abcd1234" }
  ```

  Remember the returned `roomId`.

- **7. Test real-time collaboration with Postman**

  - Open Postman → **New** → **WebSocket Request**.
  - URL: `ws://127.0.0.1:8000/ws/{roomId}` (replace `{roomId}` with your actual value, e.g. `abcd1234`).
  - Click **Connect**.
  - In the message box, choose **Text** and send:

    ```json
    {"type": "update", "code": "print('hello from client 1')"}
    ```

  - Open a second WebSocket request in Postman to the same URL and connect again.
  - When you send an `"update"` message from one client, you should see an `"update"` message appear in the other client.

- **8. Test autocomplete**

  ```bash
  curl -X POST http://127.0.0.1:8000/api/autocomplete/ \
    -H "Content-Type: application/json" \
    -d '{"code": "def ", "cursorPosition": 4, "language": "python"}'
  ```

  The response contains a simple mocked suggestion you can show in a UI.

## Architecture and Design Choices

- **Database**: Async SQLAlchemy + Postgres store the canonical room code snapshot.
- **Collaboration**: An in-memory manager keeps active websocket connections per room, pushes updates to peers, and persists the latest code to the database.
- **Autocomplete**: A rule-based helper returns simple suggestions after a typing pause (frontend responsibility).
- **Extensibility**: Additional transports (e.g., Redis pub/sub) can be slotted into the collaboration manager to scale beyond a single process.

## Limitations and Future Improvements

- **No authentication**: anyone with a `roomId` can connect.
- **Simple conflict strategy**: last-writer-wins; there is no OT/CRDT or cursor sharing.
- **Single-process collaboration manager**: in-memory state means one backend instance; scaling horizontally would need a shared store (e.g. Redis).
- **No production hardening**: no rate limiting, no logging/metrics, no retries or backoff.
- **Minimal testing**: automated tests and CI are not implemented due to time.

Potential future work:

- Diff-aware updates and conflict resolution for richer collaboration.
- Authentication & room permissions.
- Persistent cursor/selection sharing and presence indicators.
- Replace rule-based autocomplete with an actual ML-powered service.
- Automated tests and CI pipeline.

