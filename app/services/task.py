"""
Task service - business rules for tasks, independent of HTTP or SQL.

Owns the transaction boundary (commits here, not in the repository - see
app/db/session.py and app/repositories/task.py for why this file, not
those, decides when a unit of work is complete).
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.task import TaskNotFoundError
from app.models.task import Task, TaskStatus
from app.repositories.task import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: AsyncSession, repository: TaskRepository) -> None:
        self.db = db
        self.repository = repository

    async def create_task(self, data: TaskCreate) -> Task:
        task = Task(**data.model_dump())
        await self.repository.create(task)
        await self.db.commit()
        return task

    async def get_task(self, task_id: uuid.UUID) -> Task:
        task = await self.repository.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    async def list_tasks(self, limit: int = 50, offset: int = 0) -> list[Task]:
        return await self.repository.list(limit=limit, offset=offset)

    async def update_task(self, task_id: uuid.UUID, data: TaskUpdate) -> Task:
        task = await self.get_task(task_id)

        # exclude_unset: a field the client never mentioned must not
        # overwrite existing data. A field explicitly sent as null (e.g.
        # "clear the due date") must - this is the only way to tell
        # "clear it" apart from "didn't mention it".
        updates = data.model_dump(exclude_unset=True)

        if "status" in updates:
            new_status = updates["status"]
            if new_status == TaskStatus.DONE and task.status != TaskStatus.DONE:
                updates["completed_at"] = datetime.now(UTC)
            elif new_status != TaskStatus.DONE and task.status == TaskStatus.DONE:
                updates["completed_at"] = None

        for field, value in updates.items():
            setattr(task, field, value)

        await self.db.commit()
        return task

    async def delete_task(self, task_id: uuid.UUID) -> None:
        task = await self.get_task(task_id)
        await self.repository.delete(task)
        await self.db.commit()
