"""
Application entrypoint.

Kept deliberately thin: this file's only job is to construct the FastAPI
app and wire in routers/middleware. Business logic never lives here -
it lives in services/repositories, reached through the routers we mount.
"""

from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings
from app.middleware.error_handler import register_exception_handlers

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    # debug=True enables extra tracebacks in responses - never do this in prod
    debug=settings.DEBUG,
)

register_exception_handlers(app)
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": f"{settings.APP_NAME} is running. See /docs for API documentation."
    }
