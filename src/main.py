from fastapi import FastAPI

from src.api.routes.agent_router import router as agent_router
from src.api.routes.ai_router import router as ai_router
from src.api.routes.applications import router as applications_router
from src.api.routes.companies import router as companies_router
from src.api.routes.jobs import router as jobs_router
from src.api.routes.jd_analysis_router import router as jd_analysis_router
from src.api.routes.knowledge_router import router as knowledge_router
from src.api.routes.rag_router import router as rag_router
from src.api.routes.resume_router import router as resume_router
from src.api.routes.study_task_router import router as study_task_router

app = FastAPI(
    title="Internship Tracker API",
    description="A FastAPI backend for tracking internship applications.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(companies_router, prefix="/api/v1")
app.include_router(jobs_router, prefix="/api/v1")
app.include_router(jd_analysis_router, prefix="/api/v1")
app.include_router(applications_router, prefix="/api/v1")
app.include_router(resume_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(knowledge_router, prefix="/api/v1")
app.include_router(rag_router, prefix="/api/v1")
app.include_router(study_task_router, prefix="/api/v1")
app.include_router(agent_router, prefix="/api/v1")
