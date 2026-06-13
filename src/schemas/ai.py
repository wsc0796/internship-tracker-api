from pydantic import BaseModel, Field


class JobMatchResult(BaseModel):
    score: int = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    summary: str
    study_suggestions: list[str]


class JobMatchRequest(BaseModel):
    resume_id: int


class JobMatchResponse(BaseModel):
    score: int
    matched_skills: list[str]
    missing_skills: list[str]
    summary: str
    study_suggestions: list[str]
