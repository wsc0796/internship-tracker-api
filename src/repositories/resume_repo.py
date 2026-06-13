from datetime import datetime, timezone
from typing import Protocol

from sqlalchemy.orm import Session

from src.models.resume import Resume
from src.schemas.resume import ResumeCreate, ResumeResponse, ResumeUpdate


class ResumeRepository(Protocol):
    def create(self, data: ResumeCreate) -> ResumeResponse:
        ...

    def list(self, limit: int = 20, offset: int = 0) -> list[ResumeResponse]:
        ...

    def get(self, resume_id: int) -> ResumeResponse | None:
        ...

    def update(self, resume_id: int, data: ResumeUpdate) -> ResumeResponse | None:
        ...

    def delete(self, resume_id: int) -> bool:
        ...


class SqlAlchemyResumeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: ResumeCreate) -> ResumeResponse:
        resume = Resume(**data.model_dump())
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return ResumeResponse.model_validate(resume)

    def list(self, limit: int = 20, offset: int = 0) -> list[ResumeResponse]:
        resumes = (
            self.db.query(Resume)
            .order_by(Resume.id)
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [ResumeResponse.model_validate(r) for r in resumes]

    def get(self, resume_id: int) -> ResumeResponse | None:
        resume = self.db.get(Resume, resume_id)
        if resume is None:
            return None
        return ResumeResponse.model_validate(resume)

    def update(self, resume_id: int, data: ResumeUpdate) -> ResumeResponse | None:
        resume = self.db.get(Resume, resume_id)
        if resume is None:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(resume, key, value)
        resume.updated_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(resume)
        return ResumeResponse.model_validate(resume)

    def delete(self, resume_id: int) -> bool:
        resume = self.db.get(Resume, resume_id)
        if resume is None:
            return False
        self.db.delete(resume)
        self.db.commit()
        return True
