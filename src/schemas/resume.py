from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ResumeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    content: str = ""
    skills: str = ""

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("resume name must not be blank")
        return stripped


class ResumeUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    content: str | None = None
    skills: str | None = None

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value
        stripped = value.strip()
        if not stripped:
            raise ValueError("resume name must not be blank")
        return stripped


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    content: str
    skills: str
    created_at: datetime
    updated_at: datetime
