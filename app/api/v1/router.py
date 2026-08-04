"""
Aggregates all v1 endpoint routers into a single router that main.py
mounts onto the app. This is the one place that knows the full set of
routes under /api/v1 - individual endpoint modules don't know about each
other, they just define their own router.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import health, version

api_router = APIRouter()

api_router.include_router(health.router, tags=["health"])
api_router.include_router(version.router, tags=["version"])

# As you build out tasks/users/auth endpoints, wire them in here, e.g.:
# from app.api.v1.endpoints import tasks, users, auth
# api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
# api_router.include_router(users.router, prefix="/users", tags=["users"])
# api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
