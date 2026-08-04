"""
Health endpoints.

Two distinct checks, intentionally NOT merged into one:

- GET /health      -> liveness. "Is the process able to respond at all?"
                      No I/O. Must return in single-digit milliseconds.
                      Used by Docker HEALTHCHECK / k8s liveness probe to
                      decide whether to KILL and restart the container.

- GET /health/db   -> readiness. "Can this instance actually do its job?"
                      Touches the database. Used by a load balancer or
                      k8s readiness probe to decide whether to ROUTE
                      traffic here - failing this does NOT kill the pod,
                      it just pulls it out of rotation until it recovers.

Conflating these two would mean a transient DB blip triggers mass
container restarts across the whole fleet (a self-inflicted outage) via
the liveness path, instead of a graceful, recoverable pause in traffic
via the readiness path.
"""

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}


@router.get("/health/db")
async def health_db(db: AsyncSession = Depends(get_db)) -> JSONResponse:
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unhealthy", "database": "unreachable"},
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": "healthy", "database": "reachable"},
    )
