# Project status

## Current phase

Phase 1 is in progress. This new workspace was empty and had no Git metadata. The first functional increment is a local, single-file Python static review through the browser and API.

## Completed

- FastAPI versioned liveness and review endpoints, OpenAPI documentation, request IDs, structured request logs and bounded JSON input.
- Python AST rules for parse errors, bare exception handlers and mutable defaults. Findings include structural evidence, line locations and deterministic fingerprints. Submitted source is analyzed in memory.
- Responsive Next.js review form with system light and dark modes, pending feedback, error handling and real findings.
- API container definition, optional PostgreSQL and Redis Compose services, and a GitHub Actions workflow for testing and building.
- SQLAlchemy PostgreSQL connection pooling, Alembic migration `0001_identity` for users, organizations and memberships, and an API readiness endpoint that checks the configured database revision.
- CI job configuration for applying, checking, rolling back and reapplying migrations against PostgreSQL.
- Pinned Ruff and mypy, configured linting for application code, migrations and tests, and added both checks to the backend CI job. Mypy covers application code and migrations.
- Architecture, security boundaries, roadmap and Windows startup instructions.

## Files

- `backend/app/`, `backend/tests/`, `backend/requirements*.txt`, `backend/Dockerfile`
- `backend/alembic.ini`, `backend/alembic/` and `backend/.dockerignore`
- `frontend/app/`, frontend Next.js and TypeScript config, package manifest and npm lockfile
- `compose.yaml`, `.env.example`, `.gitignore`, `.github/workflows/ci.yml`
- `AGENTS.md`, `ROADMAP.md`, `README.md`, `SECURITY.md`, `docs/architecture.md` and this file

## Verification

- Python 3.13.5 and Node 22.19.0 detected on Windows.
- `python -m pytest -q` passed all 10 backend tests.
- `npm install` generated the lockfile. `npm run typecheck` and `npm run build` passed.
- `docker compose --profile data config --quiet` passed. Docker warned about access to the user's Docker config and its engine pipe was unavailable.
- After Docker Desktop started, the API image built and all three Compose services started. The containerized API returned `ok` and the expected static review finding. PostgreSQL returned `1` for `SELECT 1`, and Redis returned `PONG`. Windows rejected port 5432, so this workspace uses configurable loopback port 15432.
- A live API POST and a POST through the Next.js rewrite returned the expected finding. The browser form displayed the mutable-default finding with the correct line and remediation.
- Port 8000 was occupied during smoke testing. The smoke test used loopback ports 18080 for the API and 13000 for the frontend, with `BACKEND_URL=http://127.0.0.1:18080`.
- Applied `0001_identity`, ran `alembic check`, rolled back to base, reapplied the migration and checked again in a disposable PostgreSQL database. Both schema checks found no pending operations. Applied the migration to the project database separately.
- Recreated the API container. The live readiness endpoint reported `ready` with database `current`, and the static review smoke test passed. The updated backend suite passed all 11 tests with one Starlette deprecation warning about its HTTPX test transport.
- Ruff passed, mypy reported no issues in seven source files, and the 11 backend tests passed again with the same deprecation warning.

## Limits, dependencies and deployment

The parser shares resources with the API, and the review endpoint has no authentication. Keep this increment on loopback. PostgreSQL is connected. Redis is running and reserved for the future worker. GitHub-hosted CI remains unverified. The application has no public deployment.

## Continuation point

1. Verify the GitHub Actions workflow on the configured GitHub remote before closing Phase 1.
2. Implement session revocation, tenant authorization and GitHub OAuth/App flows with mocked tests. Live checks require configured GitHub credentials and installation access.
3. Connect authorized pull request snapshots to isolated asynchronous analysis, then proceed through the roadmap gates for AI, retrieval, review publishing, dashboard, observability, evaluation and authorized deployment.
