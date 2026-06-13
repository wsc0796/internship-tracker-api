from datetime import datetime, timezone
from typing import Protocol

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.models.company import Company
from src.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate


class CompanyRepository(Protocol):
    def create(self, data: CompanyCreate) -> CompanyRead:
        ...

    def list(self, limit: int = 20, offset: int = 0) -> list[CompanyRead]:
        ...

    def get(self, company_id: int) -> CompanyRead | None:
        ...

    def update(self, company_id: int, data: CompanyUpdate) -> CompanyRead | None:
        ...

    def delete(self, company_id: int) -> bool:
        ...

    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool:
        ...

    def count(self) -> int:
        ...


class DataIntegrityError(Exception):
    pass


class SqlAlchemyCompanyRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: CompanyCreate) -> CompanyRead:
        company = Company(**data.model_dump())
        self.db.add(company)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise DataIntegrityError()
        self.db.refresh(company)
        return CompanyRead.model_validate(company)

    def list(self, limit: int = 20, offset: int = 0) -> list[CompanyRead]:
        companies = (
            self.db.query(Company)
            .order_by(Company.id)
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [CompanyRead.model_validate(c) for c in companies]

    def get(self, company_id: int) -> CompanyRead | None:
        company = self.db.get(Company, company_id)
        if company is None:
            return None
        return CompanyRead.model_validate(company)

    def update(self, company_id: int, data: CompanyUpdate) -> CompanyRead | None:
        company = self.db.get(Company, company_id)
        if company is None:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(company, key, value)
        company.updated_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(company)
        return CompanyRead.model_validate(company)

    def delete(self, company_id: int) -> bool:
        company = self.db.get(Company, company_id)
        if company is None:
            return False
        self.db.delete(company)
        self.db.commit()
        return True

    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool:
        normalized = name.strip()
        query = self.db.query(Company).filter(
            func.lower(Company.name) == normalized.lower()
        )
        if exclude_id is not None:
            query = query.filter(Company.id != exclude_id)
        return query.first() is not None

    def count(self) -> int:
        return self.db.query(Company).count()
