from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.ai.llm_client import LLMNotConfiguredError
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
from src.config import CORS_ALLOW_ORIGINS

app = FastAPI(
    title="Internship Tracker API",
    description="A FastAPI backend for tracking internship applications.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in CORS_ALLOW_ORIGINS.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(LLMNotConfiguredError)
async def llm_not_configured_handler(
    _request: Request, _exc: LLMNotConfiguredError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "code": "LLM_NOT_CONFIGURED",
            "message": "LLM_API_KEY is not configured. Set the environment variable in .env.",
            "hint": "CRUD endpoints remain available without an API key.",
        },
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
