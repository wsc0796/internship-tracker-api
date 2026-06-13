# Agentic Internship Coach — Project Context

## Goal

Build a portfolio-ready FastAPI backend for internship application management
with AI-powered job matching, RAG-based learning assistance, and a tool-calling Agent.

## Current Phase

Phase 9 complete — all MVP milestones delivered.

Implemented:
- Company / Job / Application / Resume CRUD with layered architecture
- SQLite + SQLAlchemy + Alembic (7 migrations)
- Status state machine with idempotent transitions
- Cascade delete protection (has-children → 409)
- LLM client (OpenAI-compatible, lazy init, 30s timeout, 1 retry)
- AI job-resume matching with Pydantic validation (POST /api/v1/ai/jobs/{id}/match)
- AiCallLog audit trail for every LLM call
- Redis cache for AI results with graceful degradation
- KnowledgeDocument CRUD for learning notes
- Keyword RAG (jieba + TF matching + LLM answer with sources)
- StudyTask CRUD for learning task management
- Controlled ReAct Agent with tool whitelist, Pydantic args validation,
  create_tasks safety switch, duplicate-call detection, max-iterations cap
- AgentCallLog audit trail
- Docker + docker-compose with auto-migration on startup
- GitHub Actions CI (ruff + pytest + coverage)

## Architecture Rule

```
routes → services → repositories → models
  ↓         ↓           ↓            ↓
HTTP层    业务规则    数据访问     ORM + DB
```

- `src/api/routes/` — HTTP endpoints, error translation
- `src/services/` — business rules, domain exceptions
- `src/repositories/` — data access, SQLAlchemy queries
- `src/models/` — SQLAlchemy ORM models
- `src/schemas/` — Pydantic request/response models
- `src/ai/` — LLM client + prompt templates
- `src/cache/` — Redis client + cache helpers
- `src/rag/` — keyword retriever + RAG service
- `src/agent/` — tool registry + ReAct loop + prompts

## Validation

```powershell
ruff check .
pytest -v --cov=src --cov-report=term-missing --cov-fail-under=80
```

## Run

```powershell
alembic upgrade head
uvicorn src.main:app --reload
```

## Test Conventions

- Tests use in-memory SQLite via `Base.metadata.create_all`
- No real LLM calls in tests — use `unittest.mock.patch`
- Database session override via `app.dependency_overrides[get_db]`
