"""
Shared FastAPI dependency providers for v1 endpoints.

One place to assemble a service's full dependency chain, so endpoint
functions just declare `Depends(get_task_service)` instead of each
repeating "build a repository, then a service" themselves.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.task import TaskRepository
from app.services.task import TaskService


def get_task_service(db: AsyncSession = Depends(get_db)) -> TaskService:
    return TaskService(db, TaskRepository(db))
