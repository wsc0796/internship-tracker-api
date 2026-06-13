from typing import Any, Callable

from pydantic import BaseModel, Field


class ToolSpec:
    def __init__(
        self,
        *,
        description: str,
        args_model: type[BaseModel],
        function: Callable[..., Any],
    ) -> None:
        self.description = description
        self.args_model = args_model
        self.function = function


class GetJobRequirementsArgs(BaseModel):
    job_id: int


class GetResumeSkillsArgs(BaseModel):
    resume_id: int


class SearchLearningNotesArgs(BaseModel):
    query: str = Field(min_length=1)


class CreateStudyTaskArgs(BaseModel):
    title: str = Field(min_length=1)
    priority: str = Field(default="medium")
    description: str = ""
    related_job_id: int | None = None
