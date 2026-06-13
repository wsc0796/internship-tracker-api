from datetime import datetime, timezone
from typing import Protocol

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.models.application import Application
from src.models.enums import ApplicationStatus
from src.repositories.company import DataIntegrityError
from src.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationUpdate,
)


class ApplicationRepository(Protocol):
    def create(self, data: ApplicationCreate) -> ApplicationResponse:
        ...

    def list(
        self,
        job_id: int | None = None,
        status: ApplicationStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ApplicationResponse]:
        ...

    def get(self, application_id: int) -> ApplicationResponse | None:
        ...

    def update(
        self, application_id: int, data: ApplicationUpdate
    ) -> ApplicationResponse | None:
        ...

    def update_status(
        self,
        application_id: int,
        status: ApplicationStatus,
        extra_updates: dict | None = None,
    ) -> ApplicationResponse | None:
        ...

    def delete(self, application_id: int) -> bool:
        ...

    def exists_by_job_id(self, job_id: int) -> bool:
        ...

    def count_by_job_id(self, job_id: int) -> int:
        ...


class SqlAlchemyApplicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: ApplicationCreate) -> ApplicationResponse:
        application = Application(
            job_id=data.job_id,
            notes=data.notes or "",
            applied_at=data.applied_at,
            next_step_at=data.next_step_at,
        )
        self.db.add(application)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise DataIntegrityError()
        self.db.refresh(application)
        return ApplicationResponse.model_validate(application)

    def list(
        self,
        job_id: int | None = None,
        status: ApplicationStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ApplicationResponse]:
        query = self.db.query(Application).order_by(Application.id)
        if job_id is not None:
            query = query.filter(Application.job_id == job_id)
        if status is not None:
            query = query.filter(Application.status == status.value)
        apps = query.offset(offset).limit(limit).all()
        return [ApplicationResponse.model_validate(a) for a in apps]

    def get(self, application_id: int) -> ApplicationResponse | None:
        app = self.db.get(Application, application_id)
        if app is None:
            return None
        return ApplicationResponse.model_validate(app)

    def update(
        self, application_id: int, data: ApplicationUpdate
    ) -> ApplicationResponse | None:
        app = self.db.get(Application, application_id)
        if app is None:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(app, key, value)
        app.updated_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(app)
        return ApplicationResponse.model_validate(app)

    def update_status(
        self,
        application_id: int,
        status: ApplicationStatus,
        extra_updates: dict | None = None,
    ) -> ApplicationResponse | None:
        app = self.db.get(Application, application_id)
        if app is None:
            return None

        app.status = status.value
        app.updated_at = datetime.now(timezone.utc)
        if extra_updates:
            for key, value in extra_updates.items():
                setattr(app, key, value)

        self.db.commit()
        self.db.refresh(app)
        return ApplicationResponse.model_validate(app)

    def delete(self, application_id: int) -> bool:
        app = self.db.get(Application, application_id)
        if app is None:
            return False
        self.db.delete(app)
        self.db.commit()
        return True

    def exists_by_job_id(self, job_id: int) -> bool:
        return (
            self.db.query(Application)
            .filter(Application.job_id == job_id)
            .first()
            is not None
        )

    def count_by_job_id(self, job_id: int) -> int:
        return (
            self.db.query(Application)
            .filter(Application.job_id == job_id)
            .count()
        )
