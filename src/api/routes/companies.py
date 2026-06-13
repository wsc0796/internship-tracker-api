from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_company_service
from src.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate
from src.services.company import (
    CompanyHasJobsError,
    CompanyNotFoundError,
    CompanyService,
    DuplicateCompanyNameError,
)

router = APIRouter(prefix="/companies", tags=["companies"])


def company_not_found_error(error: CompanyNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "COMPANY_NOT_FOUND",
            "message": str(error),
            "details": {"company_id": error.company_id},
        },
    )


def duplicate_company_name_error(error: DuplicateCompanyNameError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "DUPLICATE_COMPANY_NAME",
            "message": str(error),
            "details": {"name": error.name},
        },
    )


def company_has_jobs_error(error: CompanyHasJobsError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "COMPANY_HAS_JOBS",
            "message": str(error),
            "details": {"company_id": error.company_id, "job_count": error.job_count},
        },
    )


@router.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(
    data: CompanyCreate,
    service: Annotated[CompanyService, Depends(get_company_service)],
) -> CompanyRead:
    try:
        return service.create_company(data)
    except DuplicateCompanyNameError as error:
        raise duplicate_company_name_error(error) from error


@router.get("", response_model=list[CompanyRead])
def list_companies(
    service: Annotated[CompanyService, Depends(get_company_service)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[CompanyRead]:
    return service.list_companies(limit=limit, offset=offset)


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(
    company_id: int,
    service: Annotated[CompanyService, Depends(get_company_service)],
) -> CompanyRead:
    try:
        return service.get_company(company_id)
    except CompanyNotFoundError as error:
        raise company_not_found_error(error) from error


@router.put("/{company_id}", response_model=CompanyRead)
def update_company(
    company_id: int,
    data: CompanyUpdate,
    service: Annotated[CompanyService, Depends(get_company_service)],
) -> CompanyRead:
    try:
        return service.update_company(company_id, data)
    except CompanyNotFoundError as error:
        raise company_not_found_error(error) from error
    except DuplicateCompanyNameError as error:
        raise duplicate_company_name_error(error) from error


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company(
    company_id: int,
    service: Annotated[CompanyService, Depends(get_company_service)],
) -> None:
    try:
        service.delete_company(company_id)
    except CompanyNotFoundError as error:
        raise company_not_found_error(error) from error
    except CompanyHasJobsError as error:
        raise company_has_jobs_error(error) from error

