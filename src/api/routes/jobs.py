from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_job_service
from src.schemas.job import JobCreate, JobResponse, JobUpdate
from src.services.job import (
    CompanyReferenceNotFoundError,
    DuplicateJobTitleError,
    JobHasApplicationsError,
    JobNotFoundError,
    JobService,
)

router = APIRouter(prefix="/jobs", tags=["jobs"])


def job_not_found_error(error: JobNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "JOB_NOT_FOUND",
            "message": str(error),
            "details": {"job_id": error.job_id},
        },
    )


def duplicate_job_title_error(error: DuplicateJobTitleError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "DUPLICATE_JOB_TITLE",
            "message": str(error),
            "details": {"title": error.title, "company_id": error.company_id},
        },
    )


def company_not_found_error(error: CompanyReferenceNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "COMPANY_NOT_FOUND",
            "message": str(error),
            "details": {"company_id": error.company_id},
        },
    )


def job_has_applications_error(error: JobHasApplicationsError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "JOB_HAS_APPLICATIONS",
            "message": str(error),
            "details": {"job_id": error.job_id, "app_count": error.app_count},
        },
    )


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    data: JobCreate,
    service: Annotated[JobService, Depends(get_job_service)],
) -> JobResponse:
    try:
        return service.create_job(data)
    except CompanyReferenceNotFoundError as error:
        raise company_not_found_error(error) from error
    except DuplicateJobTitleError as error:
        raise duplicate_job_title_error(error) from error


@router.get("", response_model=list[JobResponse])
def list_jobs(
    service: Annotated[JobService, Depends(get_job_service)],
    company_id: int | None = Query(default=None),
    tech_stack: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[JobResponse]:
    return service.list_jobs(
        company_id=company_id, tech_stack=tech_stack, limit=limit, offset=offset
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    service: Annotated[JobService, Depends(get_job_service)],
) -> JobResponse:
    try:
        return service.get_job(job_id)
    except JobNotFoundError as error:
        raise job_not_found_error(error) from error


@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    data: JobUpdate,
    service: Annotated[JobService, Depends(get_job_service)],
) -> JobResponse:
    try:
        return service.update_job(job_id, data)
    except JobNotFoundError as error:
        raise job_not_found_error(error) from error
    except DuplicateJobTitleError as error:
        raise duplicate_job_title_error(error) from error


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    service: Annotated[JobService, Depends(get_job_service)],
) -> None:
    try:
        service.delete_job(job_id)
    except JobNotFoundError as error:
        raise job_not_found_error(error) from error
    except JobHasApplicationsError as error:
        raise job_has_applications_error(error) from error
