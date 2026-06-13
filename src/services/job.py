from src.repositories.application import ApplicationRepository
from src.repositories.company import CompanyRepository, DataIntegrityError
from src.repositories.job import JobRepository
from src.schemas.job import JobCreate, JobResponse, JobUpdate


class JobNotFoundError(Exception):
    def __init__(self, job_id: int) -> None:
        self.job_id = job_id
        super().__init__(f"Job with id {job_id} was not found")


class DuplicateJobTitleError(Exception):
    def __init__(self, title: str, company_id: int) -> None:
        self.title = title
        self.company_id = company_id
        super().__init__(
            f"Job with title {title!r} already exists in company {company_id}"
        )


class CompanyReferenceNotFoundError(Exception):
    def __init__(self, company_id: int) -> None:
        self.company_id = company_id
        super().__init__(f"Company with id {company_id} was not found")


class JobHasApplicationsError(Exception):
    def __init__(self, job_id: int, app_count: int) -> None:
        self.job_id = job_id
        self.app_count = app_count
        super().__init__(
            f"Cannot delete job {job_id}: {app_count} application(s) exist"
        )


class JobService:
    def __init__(
        self,
        job_repository: JobRepository,
        company_repository: CompanyRepository,
        application_repository: ApplicationRepository,
    ) -> None:
        self.job_repository = job_repository
        self.company_repository = company_repository
        self.application_repository = application_repository

    def create_job(self, data: JobCreate) -> JobResponse:
        if self.company_repository.get(data.company_id) is None:
            raise CompanyReferenceNotFoundError(data.company_id)

        if self.job_repository.exists_by_title_and_company(
            data.title, data.company_id
        ):
            raise DuplicateJobTitleError(data.title, data.company_id)

        try:
            return self.job_repository.create(data)
        except DataIntegrityError:
            raise DuplicateJobTitleError(data.title, data.company_id)

    def list_jobs(
        self,
        company_id: int | None = None,
        tech_stack: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[JobResponse]:
        return self.job_repository.list(
            company_id=company_id, tech_stack=tech_stack, limit=limit, offset=offset
        )

    def get_job(self, job_id: int) -> JobResponse:
        job = self.job_repository.get(job_id)
        if job is None:
            raise JobNotFoundError(job_id)
        return job

    def update_job(self, job_id: int, data: JobUpdate) -> JobResponse:
        job = self.job_repository.get(job_id)
        if job is None:
            raise JobNotFoundError(job_id)

        if data.title is not None and self.job_repository.exists_by_title_and_company(
            data.title, job.company_id, exclude_id=job_id
        ):
            raise DuplicateJobTitleError(data.title, job.company_id)

        updated = self.job_repository.update(job_id, data)
        if updated is None:
            raise JobNotFoundError(job_id)
        return updated

    def delete_job(self, job_id: int) -> None:
        if self.job_repository.get(job_id) is None:
            raise JobNotFoundError(job_id)

        app_count = self.application_repository.count_by_job_id(job_id)
        if app_count > 0:
            raise JobHasApplicationsError(job_id, app_count)

        self.job_repository.delete(job_id)
