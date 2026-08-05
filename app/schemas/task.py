"""
Task schemas - the API-facing shape of a task, in each direction.

Three distinct schemas, not one, because "what a task looks like" is a
different question depending on who's asking:
  - TaskCreate: what a client is allowed to send to make a task.
  - TaskUpdate: what a client is allowed to send to change one - every
    field optional, since a PATCH shouldn't require resending the whole
    resource.
  - TaskRead:   what the server sends back, including server-owned
    fields (id, timestamps) a client never sets directly.

TaskStatus/TaskPriority are imported from the model, not redefined here -
one allowed-values list, not two that can drift apart.
"""

import uuid
from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.task import TaskPriority, TaskStatus


def _end_of_day(value: datetime | None) -> datetime | None:
    """Normalize a due_date to 23:59:59 on the given day, in UTC if no
    timezone was supplied - "due" always means "by end of that day",
    regardless of how precisely the client specified the time."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.replace(hour=23, minute=59, second=59, microsecond=0)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    # status is intentionally absent: every new task starts as TODO
    # (the model's default) - that's a system decision, not a client one.
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value: datetime | None) -> datetime | None:
        return _end_of_day(value)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value: datetime | None) -> datetime | None:
        return _end_of_day(value)


class TaskRead(BaseModel):
    # from_attributes lets Pydantic build this from a Task ORM instance
    # (reading .id, .title, ... as attributes) instead of only a dict -
    # required, since a repository hands back Task objects, not dicts.
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
