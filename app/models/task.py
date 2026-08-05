"""
Task model - the database-facing shape of a task.

Not to be confused with the schemas in app/schemas/task.py: this file
describes a Postgres row. Schemas describe an API request/response.
They will look similar for Task today, but they answer different
questions (e.g. a schema never has a password_hash; a model never knows
what HTTP status code to return) and must stay separate.
"""

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, String, Uuid, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Task(Base):
    __tablename__ = "tasks"

    # Without this, server-generated columns (updated_at's onupdate)
    # aren't re-fetched until something next accesses the attribute -
    # under AsyncSession that lazy fetch happens outside any awaited
    # context and raises MissingGreenlet. eager_defaults forces
    # SQLAlchemy to fetch them via RETURNING inside the awaited
    # flush/commit itself, for both inserts and updates.
    __mapper_args__ = {"eager_defaults": True}

    # Generated in Python (uuid.uuid4) before insert, not by Postgres -
    # simpler than a server-side default, no DB extension required.
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)

    # SAEnum stores this as a native Postgres ENUM type, so the database
    # itself rejects any value outside TaskStatus/TaskPriority - not just
    # Python. That's the "belt and suspenders" validation from earlier.
    #
    # values_callable is required: SQLAlchemy's default is to store a
    # Python enum's *member name* ("TODO"), not its *value* ("todo"). We
    # want the lowercase values (they're what a JSON API should return),
    # so we explicitly tell it to use .value instead.
    status: Mapped[TaskStatus] = mapped_column(
        SAEnum(
            TaskStatus,
            name="task_status",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=TaskStatus.TODO,
    )
    priority: Mapped[TaskPriority] = mapped_column(
        SAEnum(
            TaskPriority,
            name="task_priority",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=TaskPriority.MEDIUM,
    )

    # Every datetime column here is timezone-aware (stored as UTC) -
    # a naive timestamp is ambiguous the moment two users are in
    # different timezones.
    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # server_default/onupdate: stamped by Postgres itself on every write,
    # regardless of which code path performed it - unlike id/status/priority
    # above, this must be true unconditionally, so it can't be a Python-side
    # default that only fires through the ORM.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Not auto-stamped: only set by application logic, the moment status
    # actually transitions to DONE. Left nullable because most tasks are
    # never completed.
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # user_id intentionally omitted: it would be a foreign key to a users
    # table that doesn't exist yet. Added in Phase 3 once User exists.
