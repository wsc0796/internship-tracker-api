import json
from unittest.mock import patch

from fastapi.testclient import TestClient

BASE = "/api/v1"

FAKE_LLM_RESPONSE = json.dumps(
    {
        "score": 82,
        "matched_skills": ["Python", "FastAPI"],
        "missing_skills": ["Docker"],
        "summary": "匹配度高",
        "study_suggestions": ["学 Docker"],
    }
)

CACHED_RESULT = {
    "score": 82,
    "matched_skills": ["Python", "FastAPI"],
    "missing_skills": ["Docker"],
    "summary": "匹配度高",
    "study_suggestions": ["学 Docker"],
}


def _create_company(client: TestClient, name: str = "字节跳动") -> int:
    resp = client.post(f"{BASE}/companies", json={"name": name})
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_job(
    client: TestClient, company_id: int, title: str = "后端实习生"
) -> int:
    resp = client.post(
        f"{BASE}/jobs",
        json={
            "company_id": company_id,
            "title": title,
            "jd_text": "需要Python",
            "requirements": "熟悉Web框架",
            "tech_stack": "Python,FastAPI",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_resume(client: TestClient, name: str = "后端实习简历") -> int:
    resp = client.post(
        f"{BASE}/resumes",
        json={
            "name": name,
            "content": "我会Python",
            "skills": "Python,FastAPI",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_cache_miss_then_hit(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    resume_id = _create_resume(client)

    # First call: cache miss → LLM is called
    with patch(
        "src.services.job_matching_service.get_cached_match",
        return_value=None,
    ), patch(
        "src.services.job_matching_service.set_cached_match",
        return_value=None,
    ), patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ) as mock_llm:
        resp1 = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": resume_id},
        )
        assert resp1.status_code == 200
        assert mock_llm.call_count == 1

    # Second call: cache hit → LLM is NOT called
    with patch(
        "src.services.job_matching_service.get_cached_match",
        return_value=CACHED_RESULT,
    ), patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ) as mock_llm2:
        resp2 = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": resume_id},
        )
        assert resp2.status_code == 200
        assert resp2.json()["score"] == 82
        assert mock_llm2.call_count == 0


def test_redis_unavailable_still_returns_result(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    resume_id = _create_resume(client)

    with patch(
        "src.cache.ai_result_cache.get_cached_match", return_value=None
    ), patch(
        "src.cache.ai_result_cache.set_cached_match", return_value=None
    ), patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ):
        resp = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": resume_id},
        )

    assert resp.status_code == 200
    assert resp.json()["score"] == 82
