from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_study_task_service
from src.schemas.study_task import (
    StudyTaskCreate,
    StudyTaskResponse,
    StudyTaskStatusUpdate,
)
from src.services.study_task_service import StudyTaskNotFoundError, StudyTaskService

router = APIRouter(prefix="/study-tasks", tags=["study-tasks"])


@router.post(
    "", response_model=StudyTaskResponse, status_code=status.HTTP_201_CREATED
)
def create_task(
    data: StudyTaskCreate,
    service: Annotated[StudyTaskService, Depends(get_study_task_service)],
) -> StudyTaskResponse:
    return service.create(data)


@router.get("", response_model=list[StudyTaskResponse])
def list_tasks(
    service: Annotated[StudyTaskService, Depends(get_study_task_service)],
    task_status: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[StudyTaskResponse]:
    return service.list(
        status=task_status, priority=priority, limit=limit, offset=offset
    )


@router.get("/{task_id}", response_model=StudyTaskResponse)
def get_task(
    task_id: int,
    service: Annotated[StudyTaskService, Depends(get_study_task_service)],
) -> StudyTaskResponse:
    try:
        return service.get(task_id)
    except StudyTaskNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.patch("/{task_id}/status", response_model=StudyTaskResponse)
def patch_task_status(
    task_id: int,
    data: StudyTaskStatusUpdate,
    service: Annotated[StudyTaskService, Depends(get_study_task_service)],
) -> StudyTaskResponse:
    try:
        return service.update_status(task_id, data)
    except StudyTaskNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    service: Annotated[StudyTaskService, Depends(get_study_task_service)],
) -> None:
    try:
        service.delete(task_id)
    except StudyTaskNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
