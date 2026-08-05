import uuid

from app.exceptions.base import AppError


class TaskNotFoundError(AppError):
    status_code = 404

    def __init__(self, task_id: uuid.UUID) -> None:
        self.task_id = task_id
        super().__init__(f"Task {task_id} not found")
