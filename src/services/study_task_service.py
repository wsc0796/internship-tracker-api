from datetime import datetime, timezone

from src.repositories.study_task_repo import StudyTaskRepository
from src.schemas.study_task import (
    StudyTaskCreate,
    StudyTaskResponse,
    StudyTaskStatusUpdate,
)


class StudyTaskNotFoundError(Exception):
    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Study task with id {task_id} was not found")


class StudyTaskService:
    def __init__(self, repository: StudyTaskRepository) -> None:
        self.repository = repository

    def create(self, data: StudyTaskCreate) -> StudyTaskResponse:
        return self.repository.create(data)

    def list(
        self,
        status: str | None = None,
        priority: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[StudyTaskResponse]:
        return self.repository.list(
            status=status, priority=priority, limit=limit, offset=offset
        )

    def get(self, task_id: int) -> StudyTaskResponse:
        task = self.repository.get(task_id)
        if task is None:
            raise StudyTaskNotFoundError(task_id)
        return task

    def update_status(
        self, task_id: int, data: StudyTaskStatusUpdate
    ) -> StudyTaskResponse:
        task = self.repository.get(task_id)
        if task is None:
            raise StudyTaskNotFoundError(task_id)

        extra_updates: dict = {}
        if data.status == "done" and task.completed_at is None:
            extra_updates["completed_at"] = datetime.now(timezone.utc)

        updated = self.repository.update_status(task_id, data.status, extra_updates)
        if updated is None:
            raise StudyTaskNotFoundError(task_id)
        return updated

    def delete(self, task_id: int) -> None:
        deleted = self.repository.delete(task_id)
        if not deleted:
            raise StudyTaskNotFoundError(task_id)
