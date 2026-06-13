from src.repositories.company import CompanyRepository, DataIntegrityError
from src.repositories.job import JobRepository
from src.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate


class CompanyNotFoundError(Exception):
    def __init__(self, company_id: int) -> None:
        self.company_id = company_id
        super().__init__(f"Company with id {company_id} was not found")


class DuplicateCompanyNameError(Exception):
    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Company with name {name!r} already exists")


class CompanyHasJobsError(Exception):
    def __init__(self, company_id: int, job_count: int) -> None:
        self.company_id = company_id
        self.job_count = job_count
        super().__init__(
            f"Cannot delete company {company_id}: {job_count} job(s) exist"
        )


class CompanyService:
    def __init__(
        self,
        repository: CompanyRepository,
        job_repository: JobRepository,
    ) -> None:
        self.repository = repository
        self.job_repository = job_repository

    def create_company(self, data: CompanyCreate) -> CompanyRead:
        if self.repository.exists_by_name(data.name):
            raise DuplicateCompanyNameError(data.name)
        try:
            return self.repository.create(data)
        except DataIntegrityError:
            raise DuplicateCompanyNameError(data.name)

    def list_companies(self, limit: int = 20, offset: int = 0) -> list[CompanyRead]:
        return self.repository.list(limit=limit, offset=offset)

    def get_company(self, company_id: int) -> CompanyRead:
        company = self.repository.get(company_id)
        if company is None:
            raise CompanyNotFoundError(company_id)
        return company

    def update_company(self, company_id: int, data: CompanyUpdate) -> CompanyRead:
        if data.name is not None and self.repository.exists_by_name(
            data.name, exclude_id=company_id
        ):
            raise DuplicateCompanyNameError(data.name)

        company = self.repository.update(company_id, data)
        if company is None:
            raise CompanyNotFoundError(company_id)
        return company

    def delete_company(self, company_id: int) -> None:
        if self.repository.get(company_id) is None:
            raise CompanyNotFoundError(company_id)

        job_count = self.job_repository.count_by_company_id(company_id)
        if job_count > 0:
            raise CompanyHasJobsError(company_id, job_count)

        self.repository.delete(company_id)
