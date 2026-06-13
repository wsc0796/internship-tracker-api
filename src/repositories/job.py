from datetime import datetime, timezone
from typing import Protocol

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.models.job import Job
from src.repositories.company import DataIntegrityError
from src.schemas.job import JobCreate, JobResponse, JobUpdate


class JobRepository(Protocol):
    def create(self, data: JobCreate) -> JobResponse:
        ...

    def list(
        self,
        company_id: int | None = None,
        tech_stack: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[JobResponse]:
        ...

    def get(self, job_id: int) -> JobResponse | None:
        ...

    def update(self, job_id: int, data: JobUpdate) -> JobResponse | None:
        ...

    def delete(self, job_id: int) -> bool:
        ...

    def exists_by_title_and_company(
        self, title: str, company_id: int, exclude_id: int | None = None
    ) -> bool:
        ...

    def count_by_company_id(self, company_id: int) -> int:
        ...


class SqlAlchemyJobRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: JobCreate) -> JobResponse:
        job = Job(**data.model_dump())
        self.db.add(job)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise DataIntegrityError()
        self.db.refresh(job)
        return JobResponse.model_validate(job)

    def list(
        self,
        company_id: int | None = None,
        tech_stack: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[JobResponse]:
        query = self.db.query(Job).order_by(Job.id)
        if company_id is not None:
            query = query.filter(Job.company_id == company_id)
        if tech_stack is not None:
            keyword = tech_stack.strip().lower()
            query = query.filter(func.lower(Job.tech_stack).contains(keyword))
        jobs = query.offset(offset).limit(limit).all()
        return [JobResponse.model_validate(j) for j in jobs]

    def get(self, job_id: int) -> JobResponse | None:
        job = self.db.get(Job, job_id)
        if job is None:
            return None
        return JobResponse.model_validate(job)

    def update(self, job_id: int, data: JobUpdate) -> JobResponse | None:
        job = self.db.get(Job, job_id)
        if job is None:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(job, key, value)
        job.updated_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(job)
        return JobResponse.model_validate(job)

    def delete(self, job_id: int) -> bool:
        job = self.db.get(Job, job_id)
        if job is None:
            return False
        self.db.delete(job)
        self.db.commit()
        return True

    def exists_by_title_and_company(
        self, title: str, company_id: int, exclude_id: int | None = None
    ) -> bool:
        normalized = title.strip()
        query = self.db.query(Job).filter(
            func.lower(Job.title) == normalized.lower(),
            Job.company_id == company_id,
        )
        if exclude_id is not None:
            query = query.filter(Job.id != exclude_id)
        return query.first() is not None

    def count_by_company_id(self, company_id: int) -> int:
        return self.db.query(Job).filter(Job.company_id == company_id).count()
