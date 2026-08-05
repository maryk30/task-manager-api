"""
Task repository - all direct database access for Task, behind a class.

The service layer knows business rules but must not know SQLAlchemy
exists. This is the one place that does.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task


class TaskRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, task: Task) -> Task:
        self.db.add(task)
        await self.db.flush()
        return task

    async def get(self, task_id: uuid.UUID) -> Task | None:
        return await self.db.get(Task, task_id)

    async def list(self, limit: int = 50, offset: int = 0) -> list[Task]:
        result = await self.db.execute(
            select(Task).order_by(Task.created_at.desc()).limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def delete(self, task: Task) -> None:
        await self.db.delete(task)
        await self.db.flush()
