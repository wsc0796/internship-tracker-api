from src.repositories.resume_repo import ResumeRepository
from src.schemas.resume import ResumeCreate, ResumeResponse, ResumeUpdate


class ResumeNotFoundError(Exception):
    def __init__(self, resume_id: int) -> None:
        self.resume_id = resume_id
        super().__init__(f"Resume with id {resume_id} was not found")


class ResumeService:
    def __init__(self, repository: ResumeRepository) -> None:
        self.repository = repository

    def create_resume(self, data: ResumeCreate) -> ResumeResponse:
        return self.repository.create(data)

    def list_resumes(self, limit: int = 20, offset: int = 0) -> list[ResumeResponse]:
        return self.repository.list(limit=limit, offset=offset)

    def get_resume(self, resume_id: int) -> ResumeResponse:
        resume = self.repository.get(resume_id)
        if resume is None:
            raise ResumeNotFoundError(resume_id)
        return resume

    def update_resume(self, resume_id: int, data: ResumeUpdate) -> ResumeResponse:
        resume = self.repository.update(resume_id, data)
        if resume is None:
            raise ResumeNotFoundError(resume_id)
        return resume

    def delete_resume(self, resume_id: int) -> None:
        deleted = self.repository.delete(resume_id)
        if not deleted:
            raise ResumeNotFoundError(resume_id)
