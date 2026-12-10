from fastapi import APIRouter, Response

from app.api.deps import RedisDep, SessionDep
from app.schemas.health import LiveOut, ReadyOut
from app.services import health

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def live() -> LiveOut:
    """The process is running."""
    return LiveOut()


@router.get("/ready", responses={503: {"model": ReadyOut}})
async def ready(session: SessionDep, redis: RedisDep, response: Response) -> ReadyOut:
    """The process can also reach the database and Redis."""
    checks = await health.check_dependencies(session, redis)
    ok = all(checks.values())
    if not ok:
        response.status_code = 503
    return ReadyOut(status="ok" if ok else "unavailable", checks=checks)
