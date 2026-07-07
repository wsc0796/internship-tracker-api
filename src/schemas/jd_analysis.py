from pydantic import BaseModel, Field


class JDAnalysisRequest(BaseModel):
    jd_text: str = Field(min_length=1)
    my_skills: list[str] = Field(default_factory=list)


class JDAnalysisResponse(BaseModel):
    job_type: str
    required_skills: list[str]
    bonus_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    match_score: int = Field(ge=0, le=100)
    next_actions: list[str]
