from unittest import mock

from fastapi.testclient import TestClient


def test_ai_match_returns_503_when_key_missing(client: TestClient) -> None:
    # Create a company + job + resume first so the 404s don't fire before LLM check
    client.post("/api/v1/companies", json={"name": "TestCo"})
    client.post("/api/v1/resumes", json={"name": "MyResume", "content": "Python dev"})
    job_resp = client.post(
        "/api/v1/jobs",
        json={
            "company_id": 1,
            "title": "Backend",
            "jd_text": "Python FastAPI",
            "requirements": "Python",
        },
    )
    job_id = job_resp.json()["id"]

    with mock.patch("src.ai.llm_client.LLM_API_KEY", ""):
        response = client.post(
            f"/api/v1/ai/jobs/{job_id}/match",
            json={"resume_id": 1},
        )

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "LLM_NOT_CONFIGURED"


def test_rag_returns_503_when_key_missing(client: TestClient) -> None:
    # Create a knowledge document first so RAG doesn't return early with "no docs"
    client.post(
        "/api/v1/knowledge/documents",
        json={
            "title": "FastAPI Guide",
            "content": "FastAPI is a modern Python web framework.",
            "source_type": "note",
        },
    )

    with mock.patch("src.ai.llm_client.LLM_API_KEY", ""):
        response = client.post(
            "/api/v1/rag/answer",
            json={"question": "What is FastAPI?"},
        )

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "LLM_NOT_CONFIGURED"


def test_agent_returns_503_when_key_missing(client: TestClient) -> None:
    with mock.patch("src.ai.llm_client.LLM_API_KEY", ""):
        response = client.post(
            "/api/v1/agent/chat",
            json={
                "job_id": 1,
                "resume_id": 1,
                "message": "分析我的岗位匹配度",
            },
        )

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "LLM_NOT_CONFIGURED"


def test_health_still_works_when_key_missing(client: TestClient) -> None:
    with mock.patch("src.ai.llm_client.LLM_API_KEY", ""):
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_crud_still_works_when_key_missing(client: TestClient) -> None:
    with mock.patch("src.ai.llm_client.LLM_API_KEY", ""):
        response = client.get("/api/v1/companies")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
