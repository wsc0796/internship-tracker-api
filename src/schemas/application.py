from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.models.enums import ApplicationStatus


class ApplicationCreate(BaseModel):
    job_id: int
    notes: str | None = None
    applied_at: datetime | None = None
    next_step_at: datetime | None = None


class ApplicationUpdate(BaseModel):
    notes: str | None = None
    applied_at: datetime | None = None
    next_step_at: datetime | None = None


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    status: ApplicationStatus
    applied_at: datetime | None = None
    next_step_at: datetime | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime
