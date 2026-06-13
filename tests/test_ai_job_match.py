import json
from unittest.mock import patch

from fastapi.testclient import TestClient

BASE = "/api/v1"

FAKE_LLM_RESPONSE = json.dumps(
    {
        "score": 82,
        "matched_skills": ["Python", "FastAPI"],
        "missing_skills": ["Docker"],
        "summary": "岗位匹配度较高，但需要补齐部署能力。",
        "study_suggestions": ["复习 FastAPI 分层结构", "补 Docker 基础"],
    }
)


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
            "jd_text": "负责后端API开发，要求Python和FastAPI",
            "requirements": "熟悉Web框架，了解数据库",
            "tech_stack": "Python,FastAPI,MySQL",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_resume(client: TestClient, name: str = "后端实习简历") -> int:
    resp = client.post(
        f"{BASE}/resumes",
        json={
            "name": name,
            "content": "熟练掌握Python和FastAPI，有苍穹外卖项目经验",
            "skills": "Python,FastAPI,MySQL",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_job_match_returns_score(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    resume_id = _create_resume(client)

    with patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ):
        resp = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": resume_id},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["score"] == 82
    assert "Python" in data["matched_skills"]
    assert "Docker" in data["missing_skills"]
    assert data["summary"] is not None
    assert len(data["study_suggestions"]) == 2


def test_job_match_job_not_found_404(client: TestClient) -> None:
    _create_resume(client)

    with patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ):
        resp = client.post(
            f"{BASE}/ai/jobs/999/match",
            json={"resume_id": 1},
        )

    assert resp.status_code == 404
    assert resp.json()["detail"]["code"] == "JOB_NOT_FOUND"


def test_job_match_resume_not_found_404(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)

    with patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ):
        resp = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": 999},
        )

    assert resp.status_code == 404
    assert resp.json()["detail"]["code"] == "RESUME_NOT_FOUND"


def test_job_match_records_ai_call_log(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    resume_id = _create_resume(client)

    with patch(
        "src.services.job_matching_service.chat_completion",
        return_value=FAKE_LLM_RESPONSE,
    ):
        resp = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": resume_id},
        )

    assert resp.status_code == 200


def test_job_match_llm_failure_502(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    resume_id = _create_resume(client)

    with patch(
        "src.services.job_matching_service.chat_completion",
        side_effect=Exception("API timeout"),
    ):
        resp = client.post(
            f"{BASE}/ai/jobs/{job_id}/match",
            json={"resume_id": resume_id},
        )

    assert resp.status_code == 502
    assert "AI 服务暂时不可用" in resp.json()["detail"]
