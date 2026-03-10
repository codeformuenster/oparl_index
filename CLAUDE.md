# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

OParl Index is a FastAPI backend that indexes data from OParl APIs (a German standard for parliamentary information systems, v1.1). It scrapes OParl endpoints, stores organization data in PostgreSQL, and exposes it via a REST API.

## Tech Stack

- **Python 3.13** (managed with `uv`)
- **FastAPI** with Uvicorn
- **SQLModel** (SQLAlchemy + Pydantic hybrid) for models/ORM
- **PostgreSQL 18** via Docker
- **Alembic** for database migrations
- **Docker Compose** for local development

## Commands

```bash
# Start the full stack (DB + app)
docker-compose up --build

# Run migrations
docker-compose exec app alembic upgrade head

# Run tests
docker-compose exec app pytest

# Run the OParl scraper (inside container or with DATABASE_URL set)
python backend/scripts/oparl_scraper.py <oparl-api-url>

# Install dependencies locally
uv sync
```

## Architecture

### Entry Points
- `backend/fastapi_main.py` — FastAPI app setup, mounts routers. Docs served at `/`.
- `backend/scripts/oparl_scraper.py` — CLI script that fetches organizations from any OParl endpoint (System, Body, or Organization list) with pagination support and saves them to the DB.

### Core Modules
- `backend/models.py` — SQLModel table definitions. Currently only `Organization`.
- `backend/database.py` — Engine creation, `get_db()` session dependency. Reads `DATABASE_URL` from `.env` or environment.
- `backend/organization_router.py` — Read-only router at `/organizations/` (GET list + GET by ID).

### Database
- Alembic config in `alembic.ini`, migrations in `alembic/versions/`.
- `alembic/env.py` imports models and engine from `backend.*` package imports.
- Column naming uses camelCase in the DB (e.g., `shortName`, `startDate`) mapped to snake_case Python attributes via `sa_column`.

### OParl Spec
- `specs/oparl_specs.md` contains a technical summary of OParl v1.1. Reference this when adding support for new OParl object types (Person, Meeting, Paper, etc.).
- The scraper handles the OParl navigation chain: System → Body → Organization, with pagination.

## Key Conventions

- The Docker `app` service mounts the project root at `/app` and runs uvicorn with `--reload`.
- All modules use proper package imports (e.g., `from backend.models import Organization`). Run from the project root.
- The API is read-only (GET). The scraper writes to the DB directly via SQLModel sessions.
- Default DB credentials: `postgres:postgres@db:5432/oparl_db` (in docker-compose) or via `DATABASE_URL` env var / `.env` file.
