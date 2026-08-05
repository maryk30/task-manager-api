"""
Task endpoints.

Each function does exactly one thing: call one TaskService method and
return its result. No try/except for TaskNotFoundError - that's caught
by the exception handler registered in app.middleware.error_handler and
turned into a 404 before it ever gets here.
"""

import uuid

from fastapi import APIRouter, Depends, status

from app.api.v1.dependencies import get_task_service
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.task import TaskService

router = APIRouter()


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    data: TaskCreate, service: TaskService = Depends(get_task_service)
) -> TaskRead:
    return await service.create_task(data)


@router.get("/", response_model=list[TaskRead])
async def list_tasks(
    limit: int = 50,
    offset: int = 0,
    service: TaskService = Depends(get_task_service),
) -> list[TaskRead]:
    return await service.list_tasks(limit=limit, offset=offset)


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: uuid.UUID, service: TaskService = Depends(get_task_service)
) -> TaskRead:
    return await service.get_task(task_id)


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: uuid.UUID,
    data: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.update_task(task_id, data)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: uuid.UUID, service: TaskService = Depends(get_task_service)
) -> None:
    await service.delete_task(task_id)
