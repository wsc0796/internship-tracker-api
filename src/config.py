import os

DATABASE_URL: str = os.getenv("DATABASE_URL") or "sqlite:///./internship_tracker.db"
LLM_BASE_URL: str = os.getenv("LLM_BASE_URL") or "https://api.deepseek.com/v1"
LLM_API_KEY: str = os.getenv("LLM_API_KEY") or ""
LLM_MODEL: str = os.getenv("LLM_MODEL") or "deepseek-chat"
