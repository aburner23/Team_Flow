"""Version 1 of the REST API. Each feature has its own router."""

from fastapi import APIRouter

from app.api.v1 import health

api_router = APIRouter()
api_router.include_router(health.router)
