# OParl Index

Scrapes data from [OParl](https://oparl.org/) parliamentary information APIs and serves it via a read-only REST API.

Built with FastAPI, SQLModel, PostgreSQL, and Alembic.

## Setup

Requires Docker and Docker Compose.

```bash
docker-compose up --build
docker-compose exec app alembic upgrade head
```

- API docs: http://localhost:8000
- PostgreSQL: localhost:5432

## Scraping Data

The scraper walks the OParl navigation chain (System → Bodies → entity lists) and stores Organizations, People, Memberships, Meetings, Agenda Items, Papers, Consultations, and Files.

```bash
# Full scrape
uv run python -m backend.scripts.oparl_scraper https://oparl.stadt-muenster.de/system

# Only recent items (stops at items older than the given date)
uv run python -m backend.scripts.oparl_scraper https://oparl.stadt-muenster.de/system --since 2026-01-01
```

## Database Statistics

```bash
uv run python -m backend.scripts.db_stats
```

Prints row counts and oldest/newest `created` timestamps per table.

```bash
uv run python -m backend.scripts.db_check
```

Checks for orphaned references, missing fields, broken JSON array refs, and duplicate names.

## API Endpoints

- `GET /organizations/` — List organizations (supports `skip` and `limit`)
- `GET /organizations/{id}` — Get a specific organization

## Development

```bash
# Install dependencies locally
uv sync

# Run migrations
docker-compose exec app alembic upgrade head

# Run tests
docker-compose exec app pytest
```

## License

MIT
