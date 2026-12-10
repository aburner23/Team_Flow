from httpx import AsyncClient
from redis.asyncio import Redis

from app.cache.client import get_redis
from app.main import app


async def test_live(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_ready_when_database_and_redis_are_up(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": True, "redis": True}}


async def test_ready_returns_503_when_redis_is_down(client: AsyncClient) -> None:
    broken = Redis.from_url("redis://localhost:1/0", socket_connect_timeout=0.2)
    app.dependency_overrides[get_redis] = lambda: broken
    try:
        response = await client.get("/api/v1/health/ready")
    finally:
        app.dependency_overrides.pop(get_redis)
        await broken.aclose()

    assert response.status_code == 503
    assert response.json()["checks"] == {"database": True, "redis": False}


async def test_unknown_path_uses_the_standard_error_shape(client: AsyncClient) -> None:
    response = await client.get("/api/v1/nothing-here")

    assert response.status_code == 404
    assert response.json() == {"error": {"code": "not_found", "message": "Not Found"}}


async def test_every_response_has_a_request_id(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/live", headers={"X-Request-ID": "abc-123"})
    assert response.headers["x-request-id"] == "abc-123"

    # A suspicious value is replaced, so nobody can inject text into the logs.
    response = await client.get("/api/v1/health/live", headers={"X-Request-ID": "bad value!"})
    assert response.headers["x-request-id"] != "bad value!"
