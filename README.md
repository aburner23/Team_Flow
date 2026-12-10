# TeamFlow

A real-time workspace for student and small-team group projects: tasks, idea voting,
shared documents and AI help in one place.

> **Status:** under construction. The backend foundation is in place; features are being added.

## Run it

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
docker compose up -d --build
```

| What | Where |
|---|---|
| Interactive API docs | http://localhost:8000/docs |
| Health check | http://localhost:8000/api/v1/health/ready |

## Tests

The tests use a real PostgreSQL and Redis:

```bash
docker compose exec api pytest
docker compose exec api ruff check .
```

## Stack

Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy 2 (async), Alembic, Redis,
Docker Compose, GitHub Actions.

## Layout

```
backend/app/
  api/       routes: read the request, call a service, return a schema
  services/  business rules and database queries
  models/    database tables
  schemas/   request and response shapes
  core/      settings, errors, logging
```
