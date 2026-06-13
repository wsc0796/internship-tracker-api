from datetime import datetime, timezone
from typing import Protocol

from sqlalchemy.orm import Session

from src.models.study_task import StudyTask
from src.schemas.study_task import StudyTaskCreate, StudyTaskResponse


class StudyTaskRepository(Protocol):
    def create(self, data: StudyTaskCreate) -> StudyTaskResponse:
        ...

    def list(
        self,
        status: str | None = None,
        priority: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[StudyTaskResponse]:
        ...

    def get(self, task_id: int) -> StudyTaskResponse | None:
        ...

    def update_status(
        self, task_id: int, status: str, extra_updates: dict | None = None
    ) -> StudyTaskResponse | None:
        ...

    def delete(self, task_id: int) -> bool:
        ...


class SqlAlchemyStudyTaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: StudyTaskCreate) -> StudyTaskResponse:
        task = StudyTask(**data.model_dump())
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return StudyTaskResponse.model_validate(task)

    def list(
        self,
        status: str | None = None,
        priority: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[StudyTaskResponse]:
        q = self.db.query(StudyTask).order_by(StudyTask.id)
        if status is not None:
            q = q.filter(StudyTask.status == status)
        if priority is not None:
            q = q.filter(StudyTask.priority == priority)
        tasks = q.offset(offset).limit(limit).all()
        return [StudyTaskResponse.model_validate(t) for t in tasks]

    def get(self, task_id: int) -> StudyTaskResponse | None:
        task = self.db.get(StudyTask, task_id)
        if task is None:
            return None
        return StudyTaskResponse.model_validate(task)

    def update_status(
        self, task_id: int, status: str, extra_updates: dict | None = None
    ) -> StudyTaskResponse | None:
        task = self.db.get(StudyTask, task_id)
        if task is None:
            return None

        task.status = status
        task.updated_at = datetime.now(timezone.utc)
        if extra_updates:
            for key, value in extra_updates.items():
                setattr(task, key, value)

        self.db.commit()
        self.db.refresh(task)
        return StudyTaskResponse.model_validate(task)

    def delete(self, task_id: int) -> bool:
        task = self.db.get(StudyTask, task_id)
        if task is None:
            return False
        self.db.delete(task)
        self.db.commit()
        return True
