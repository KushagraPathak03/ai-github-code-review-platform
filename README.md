# AI GitHub Code Review Platform

The first local increment reviews a Python file for parser errors, bare exception handlers and mutable default arguments. The UI reports deterministic findings with file lines, evidence and remediation. It currently accepts source pasted into the browser.

## Local development on Windows

Run the backend from one PowerShell terminal.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ruff check app alembic tests
.\.venv\Scripts\python.exe -m mypy
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --no-access-log
```

Run the frontend from a second terminal.

```powershell
cd frontend
npm ci
npm run typecheck
npm run build
npm run dev -- --hostname 127.0.0.1
```

Open the review form at `http://127.0.0.1:3000`. OpenAPI is at `http://127.0.0.1:8000/docs`. The frontend forwards API requests to loopback port 8000 by default.

From the repository root, `docker compose up --build api` provides a containerized alternative for the API. The optional `data` profile defines PostgreSQL and Redis for subsequent phases. Set a local `POSTGRES_PASSWORD` in a copy of `.env.example` before starting the data services.

To start the data services, build the API image, and apply the database schema, run these commands from the repository root.

```powershell
docker compose --profile data up -d postgres redis
docker compose --profile data build api
docker compose --profile data run --rm --no-deps api alembic upgrade head
docker compose --profile data up -d api
Invoke-RestMethod http://127.0.0.1:8000/api/v1/ready
```

The readiness endpoint reports whether the configured PostgreSQL database is at the current migration revision. Set `POSTGRES_PORT` in `.env` to change the host port. The API container uses port 5432 on the internal network. Redis is reserved for the future worker.

See [architecture](docs/architecture.md), [security boundaries](SECURITY.md) and [project status](PROJECT_STATUS.md).

Check that the API is running at `http://127.0.0.1:8000/api/v1/health`.
