from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StudyTaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    priority: str = Field(default="medium", max_length=10)
    related_job_id: int | None = None
    created_by: str = Field(default="user", max_length=10)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        return stripped


class StudyTaskStatusUpdate(BaseModel):
    status: str


class StudyTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    priority: str
    status: str
    related_job_id: int | None = None
    created_by: str
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None = None
