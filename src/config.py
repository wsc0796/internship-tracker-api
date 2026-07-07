import os

DATABASE_URL: str = os.getenv("DATABASE_URL") or "sqlite:///./internship_tracker.db"
LLM_BASE_URL: str = os.getenv("LLM_BASE_URL") or "https://api.deepseek.com/v1"
LLM_API_KEY: str = os.getenv("LLM_API_KEY") or ""
LLM_MODEL: str = os.getenv("LLM_MODEL") or "deepseek-chat"
LOG_FULL_AI_PROMPT: bool = os.getenv("LOG_FULL_AI_PROMPT", "false").lower() == "true"
CORS_ALLOW_ORIGINS: str = os.getenv(
    "CORS_ALLOW_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
