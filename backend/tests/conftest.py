"""Point the app at a separate test database BEFORE anything imports it."""

import os

from sqlalchemy.engine import make_url

_database_url = make_url(
    os.environ.get("DATABASE_URL", "postgresql+asyncpg://teamflow:teamflow@localhost:5432/teamflow")
)
os.environ["DATABASE_URL"] = _database_url.set(database="teamflow_test").render_as_string(
    hide_password=False
)

# Redis has numbered databases; tests use number 15 so they can wipe it safely.
_redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
os.environ["REDIS_URL"] = _redis_url.rsplit("/", 1)[0] + "/15"

os.environ["ENVIRONMENT"] = "test"
os.environ["LOG_LEVEL"] = "WARNING"
