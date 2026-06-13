from datetime import datetime, timezone

from src.models.enums import ApplicationStatus
from src.repositories.application import ApplicationRepository
from src.repositories.company import DataIntegrityError
from src.repositories.job import JobRepository
from src.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
    ApplicationUpdate,
)


class ApplicationNotFoundError(Exception):
    def __init__(self, application_id: int) -> None:
        self.application_id = application_id
        super().__init__(f"Application with id {application_id} was not found")


class DuplicateApplicationError(Exception):
    def __init__(self, job_id: int) -> None:
        self.job_id = job_id
        super().__init__(f"Application for job {job_id} already exists")


class InvalidStatusTransitionError(Exception):
    def __init__(self, current: ApplicationStatus, target: ApplicationStatus) -> None:
        self.current = current
        self.target = target
        super().__init__(
            f"Cannot transition from {current.value} to {target.value}"
        )


class JobReferenceNotFoundError(Exception):
    def __init__(self, job_id: int) -> None:
        self.job_id = job_id
        super().__init__(f"Job with id {job_id} was not found")


class ApplicationService:
    def __init__(
        self,
        application_repository: ApplicationRepository,
        job_repository: JobRepository,
    ) -> None:
        self.application_repository = application_repository
        self.job_repository = job_repository

    def create_application(self, data: ApplicationCreate) -> ApplicationResponse:
        if self.job_repository.get(data.job_id) is None:
            raise JobReferenceNotFoundError(data.job_id)

        if self.application_repository.exists_by_job_id(data.job_id):
            raise DuplicateApplicationError(data.job_id)

        try:
            return self.application_repository.create(data)
        except DataIntegrityError:
            raise DuplicateApplicationError(data.job_id)

    def list_applications(
        self,
        job_id: int | None = None,
        status: ApplicationStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ApplicationResponse]:
        return self.application_repository.list(
            job_id=job_id, status=status, limit=limit, offset=offset
        )

    def get_application(self, application_id: int) -> ApplicationResponse:
        application = self.application_repository.get(application_id)
        if application is None:
            raise ApplicationNotFoundError(application_id)
        return application

    def update_application(
        self, application_id: int, data: ApplicationUpdate
    ) -> ApplicationResponse:
        application = self.application_repository.get(application_id)
        if application is None:
            raise ApplicationNotFoundError(application_id)

        updated = self.application_repository.update(application_id, data)
        if updated is None:
            raise ApplicationNotFoundError(application_id)
        return updated

    def update_application_status(
        self, application_id: int, data: ApplicationStatusUpdate
    ) -> ApplicationResponse:
        application = self.application_repository.get(application_id)
        if application is None:
            raise ApplicationNotFoundError(application_id)

        if not ApplicationStatus.can_transition(application.status, data.status):
            raise InvalidStatusTransitionError(application.status, data.status)

        extra_updates: dict = {}
        if (
            application.status == ApplicationStatus.SAVED
            and data.status == ApplicationStatus.APPLIED
            and application.applied_at is None
        ):
            extra_updates["applied_at"] = datetime.now(timezone.utc)

        updated = self.application_repository.update_status(
            application_id, data.status, extra_updates
        )
        if updated is None:
            raise ApplicationNotFoundError(application_id)
        return updated

    def delete_application(self, application_id: int) -> None:
        deleted = self.application_repository.delete(application_id)
        if not deleted:
            raise ApplicationNotFoundError(application_id)
