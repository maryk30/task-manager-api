"""
Version endpoint.

Deliberately minimal right now - we haven't covered the reasoning for
this yet (objective 2). This returns just the app version from settings
so the route exists and the app boots; we'll expand it (environment,
git commit hash, build time) when we get to that objective.
"""

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/version")
async def version() -> dict[str, str]:
    return {
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }
