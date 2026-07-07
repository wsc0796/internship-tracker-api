from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from src.ai.llm_client import LLMNotConfiguredError
from src.api.dependencies import get_job_matching_service
from src.schemas.ai import JobMatchRequest, JobMatchResponse
from src.services.application import JobReferenceNotFoundError
from src.services.job_matching_service import JobMatchingService
from src.services.resume_service import ResumeNotFoundError

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/jobs/{job_id}/match", response_model=JobMatchResponse)
def match_job(
    job_id: int,
    body: JobMatchRequest,
    service: Annotated[JobMatchingService, Depends(get_job_matching_service)],
) -> JobMatchResponse:
    try:
        return service.match(job_id, body.resume_id)
    except LLMNotConfiguredError:
        raise
    except JobReferenceNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "JOB_NOT_FOUND",
                "message": str(error),
                "details": {"job_id": error.job_id},
            },
        ) from error
    except ResumeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "RESUME_NOT_FOUND",
                "message": str(error),
                "details": {"resume_id": error.resume_id},
            },
        ) from error
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI 服务暂时不可用",
        )
