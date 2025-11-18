# OParl Index API

A FastAPI backend for indexing OParl data with PostgreSQL and Alembic migrations.

## Features

- REST API for OParl data
- PostgreSQL database
- Alembic migrations
- Dockerized setup

## Prerequisites

- Docker
- Docker Compose

## Setup

1. Clone this repository
2. Create a `.env` file (optional, to override default database settings)
3. Build and start the containers:

```bash
docker-compose up --build
```

## Usage

After starting the containers:

- API documentation: http://localhost:8000
- Database: PostgreSQL running on port 5432

## API Endpoints

- `GET /organizations/` - List all organizations
- `POST /organizations/` - Create a new organization
- `GET /organizations/{id}` - Get a specific organization
- `PUT /organizations/{id}` - Update an organization
- `DELETE /organizations/{id}` - Delete an organization

## Development

To run migrations:

```bash
docker-compose exec app alembic upgrade head
```

To run tests:

```bash
docker-compose exec app pytest
```

## License

MIT