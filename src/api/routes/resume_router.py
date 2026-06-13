from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_resume_service
from src.schemas.resume import ResumeCreate, ResumeResponse, ResumeUpdate
from src.services.resume_service import ResumeNotFoundError, ResumeService

router = APIRouter(prefix="/resumes", tags=["resumes"])


def resume_not_found_error(error: ResumeNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "RESUME_NOT_FOUND",
            "message": str(error),
            "details": {"resume_id": error.resume_id},
        },
    )


@router.post("", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
def create_resume(
    data: ResumeCreate,
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> ResumeResponse:
    return service.create_resume(data)


@router.get("", response_model=list[ResumeResponse])
def list_resumes(
    service: Annotated[ResumeService, Depends(get_resume_service)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[ResumeResponse]:
    return service.list_resumes(limit=limit, offset=offset)


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: int,
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> ResumeResponse:
    try:
        return service.get_resume(resume_id)
    except ResumeNotFoundError as error:
        raise resume_not_found_error(error) from error


@router.put("/{resume_id}", response_model=ResumeResponse)
def update_resume(
    resume_id: int,
    data: ResumeUpdate,
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> ResumeResponse:
    try:
        return service.update_resume(resume_id, data)
    except ResumeNotFoundError as error:
        raise resume_not_found_error(error) from error


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    service: Annotated[ResumeService, Depends(get_resume_service)],
) -> None:
    try:
        service.delete_resume(resume_id)
    except ResumeNotFoundError as error:
        raise resume_not_found_error(error) from error
