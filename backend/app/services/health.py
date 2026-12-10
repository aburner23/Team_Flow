"""Can we reach the things we depend on?"""

import asyncio
from collections.abc import Awaitable

import structlog
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

logger = structlog.get_logger("app.health")

TIMEOUT_SECONDS = 2


async def _succeeds(name: str, check: Awaitable[object]) -> bool:
    try:
        await asyncio.wait_for(check, TIMEOUT_SECONDS)
    except Exception as exc:
        logger.warning("health_check_failed", dependency=name, error=repr(exc))
        return False
    return True


async def check_dependencies(session: AsyncSession, redis: Redis) -> dict[str, bool]:
    return {
        "database": await _succeeds("database", session.execute(text("SELECT 1"))),
        "redis": await _succeeds("redis", redis.ping()),
    }
