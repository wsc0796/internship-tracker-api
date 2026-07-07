from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from src.database import get_db
from src.rag.rag_service import RagService
from src.repositories.ai_call_log_repo import SqlAlchemyAiCallLogRepository
from src.repositories.application import SqlAlchemyApplicationRepository
from src.repositories.company import SqlAlchemyCompanyRepository
from src.repositories.job import SqlAlchemyJobRepository
from src.repositories.knowledge_repo import SqlAlchemyKnowledgeDocumentRepository
from src.repositories.resume_repo import SqlAlchemyResumeRepository
from src.repositories.study_task_repo import SqlAlchemyStudyTaskRepository
from src.services.ai_call_log_service import AiCallLogService
from src.services.application import ApplicationService
from src.services.company import CompanyService
from src.services.job import JobService
from src.services.jd_analysis import JDAnalysisService
from src.services.job_matching_service import JobMatchingService
from src.services.knowledge_service import KnowledgeService
from src.services.resume_service import ResumeService
from src.services.study_task_service import StudyTaskService


def get_company_service(
    db: Annotated[Session, Depends(get_db)],
) -> CompanyService:
    return CompanyService(
        SqlAlchemyCompanyRepository(db),
        SqlAlchemyJobRepository(db),
    )


def get_job_service(
    db: Annotated[Session, Depends(get_db)],
) -> JobService:
    return JobService(
        SqlAlchemyJobRepository(db),
        SqlAlchemyCompanyRepository(db),
        SqlAlchemyApplicationRepository(db),
    )


def get_application_service(
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationService:
    return ApplicationService(
        SqlAlchemyApplicationRepository(db),
        SqlAlchemyJobRepository(db),
    )


def get_resume_service(
    db: Annotated[Session, Depends(get_db)],
) -> ResumeService:
    return ResumeService(SqlAlchemyResumeRepository(db))


def get_job_matching_service(
    db: Annotated[Session, Depends(get_db)],
) -> JobMatchingService:
    return JobMatchingService(
        SqlAlchemyJobRepository(db),
        SqlAlchemyResumeRepository(db),
        AiCallLogService(SqlAlchemyAiCallLogRepository(db)),
    )


def get_jd_analysis_service() -> JDAnalysisService:
    return JDAnalysisService()


def get_knowledge_service(
    db: Annotated[Session, Depends(get_db)],
) -> KnowledgeService:
    return KnowledgeService(SqlAlchemyKnowledgeDocumentRepository(db))


def get_study_task_service(
    db: Annotated[Session, Depends(get_db)],
) -> StudyTaskService:
    return StudyTaskService(SqlAlchemyStudyTaskRepository(db))


def get_rag_service(
    db: Annotated[Session, Depends(get_db)],
) -> RagService:
    return RagService(
        SqlAlchemyKnowledgeDocumentRepository(db),
        AiCallLogService(SqlAlchemyAiCallLogRepository(db)),
    )
