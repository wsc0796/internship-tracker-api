from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class JobCreate(BaseModel):
    company_id: int
    title: str = Field(min_length=1, max_length=200)
    city: str | None = Field(default=None, max_length=100)
    job_type: str | None = Field(default=None, max_length=50)
    salary_range: str | None = Field(default=None, max_length=50)
    jd_text: str | None = None
    requirements: str | None = None
    tech_stack: str | None = None
    source_url: str | None = Field(default=None, max_length=500)
    status: str = Field(default="open", max_length=20)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("job title must not be blank")
        return stripped


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    city: str | None = Field(default=None, max_length=100)
    job_type: str | None = Field(default=None, max_length=50)
    salary_range: str | None = Field(default=None, max_length=50)
    jd_text: str | None = None
    requirements: str | None = None
    tech_stack: str | None = None
    source_url: str | None = Field(default=None, max_length=500)
    status: str | None = Field(default=None, max_length=20)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        stripped = value.strip()
        if not stripped:
            raise ValueError("job title must not be blank")
        return stripped


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    title: str
    city: str | None = None
    job_type: str | None = None
    salary_range: str | None = None
    jd_text: str | None = None
    requirements: str | None = None
    tech_stack: str | None = None
    source_url: str | None = None
    status: str = "open"
    created_at: datetime
    updated_at: datetime
