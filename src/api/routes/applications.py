from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_application_service
from src.models.enums import ApplicationStatus
from src.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
)
from src.services.application import (
    ApplicationNotFoundError,
    ApplicationService,
    DuplicateApplicationError,
    InvalidStatusTransitionError,
    JobReferenceNotFoundError,
)

router = APIRouter(prefix="/applications", tags=["applications"])


def application_not_found_error(error: ApplicationNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "APPLICATION_NOT_FOUND",
            "message": str(error),
            "details": {"application_id": error.application_id},
        },
    )


def duplicate_application_error(error: DuplicateApplicationError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "DUPLICATE_APPLICATION",
            "message": str(error),
            "details": {"job_id": error.job_id},
        },
    )


def invalid_status_transition_error(
    error: InvalidStatusTransitionError,
) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        detail={
            "code": "INVALID_STATUS_TRANSITION",
            "message": str(error),
            "details": {
                "current": error.current.value,
                "target": error.target.value,
            },
        },
    )


def job_not_found_error(error: JobReferenceNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "JOB_NOT_FOUND",
            "message": str(error),
            "details": {"job_id": error.job_id},
        },
    )


@router.post(
    "", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED
)
def create_application(
    data: ApplicationCreate,
    service: Annotated[ApplicationService, Depends(get_application_service)],
) -> ApplicationResponse:
    try:
        return service.create_application(data)
    except JobReferenceNotFoundError as error:
        raise job_not_found_error(error) from error
    except DuplicateApplicationError as error:
        raise duplicate_application_error(error) from error


@router.get("", response_model=list[ApplicationResponse])
def list_applications(
    service: Annotated[ApplicationService, Depends(get_application_service)],
    job_id: int | None = Query(default=None),
    status_filter: ApplicationStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[ApplicationResponse]:
    return service.list_applications(
        job_id=job_id, status=status_filter, limit=limit, offset=offset
    )


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    service: Annotated[ApplicationService, Depends(get_application_service)],
) -> ApplicationResponse:
    try:
        return service.get_application(application_id)
    except ApplicationNotFoundError as error:
        raise application_not_found_error(error) from error


@router.patch(
    "/{application_id}/status", response_model=ApplicationResponse
)
def patch_application_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    service: Annotated[ApplicationService, Depends(get_application_service)],
) -> ApplicationResponse:
    try:
        return service.update_application_status(application_id, data)
    except ApplicationNotFoundError as error:
        raise application_not_found_error(error) from error
    except InvalidStatusTransitionError as error:
        raise invalid_status_transition_error(error) from error


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    service: Annotated[ApplicationService, Depends(get_application_service)],
) -> None:
    try:
        service.delete_application(application_id)
    except ApplicationNotFoundError as error:
        raise application_not_found_error(error) from error
