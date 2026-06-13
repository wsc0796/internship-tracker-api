import json
from unittest.mock import patch

from fastapi.testclient import TestClient

BASE = "/api/v1"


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
            "requirements": "熟悉Python和FastAPI",
            "tech_stack": "Python,FastAPI,MySQL",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_resume(client: TestClient) -> int:
    resp = client.post(
        f"{BASE}/resumes",
        json={
            "name": "后端实习简历",
            "content": "我会Python和FastAPI",
            "skills": "Python,FastAPI",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_knowledge(client: TestClient, title: str, content: str) -> int:
    resp = client.post(
        f"{BASE}/knowledge/documents",
        json={"title": title, "content": content, "source_type": "note"},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


FINAL_ANSWER = json.dumps(
    {
        "type": "final",
        "reasoning_summary": "已分析岗位要求和个人技能，可以给出建议",
        "answer": "建议优先学习Docker和Redis。岗位要求这些技能但你目前不熟悉，建议制定两周学习计划。",
    }
)

TOOL_CALL_GET_JOB = json.dumps(
    {
        "type": "tool_call",
        "reasoning_summary": "需要先了解岗位要求",
        "tool": "get_job_requirements",
        "arguments": {"job_id": 1},
    }
)


def test_agent_returns_answer(client: TestClient) -> None:
    company_id = _create_company(client)
    _create_job(client, company_id)
    _create_resume(client)

    with patch("src.agent.react_loop.chat_completion", return_value=FINAL_ANSWER):
        resp = client.post(
            f"{BASE}/agent/chat",
            json={"job_id": 1, "resume_id": 1, "message": "我该怎么准备？"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert "Docker" in data["answer"]
    assert data["iterations"] >= 1


def test_agent_calls_tools(client: TestClient) -> None:
    company_id = _create_company(client)
    _create_job(client, company_id)
    _create_resume(client)

    responses = [TOOL_CALL_GET_JOB, FINAL_ANSWER]

    with patch(
        "src.agent.react_loop.chat_completion",
        side_effect=responses,
    ):
        resp = client.post(
            f"{BASE}/agent/chat",
            json={"job_id": 1, "resume_id": 1, "message": "分析岗位缺口"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert "get_job_requirements" in data["tools_called"]


def test_agent_missing_job_id_422(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/agent/chat",
        json={"message": "hello"},
    )
    assert resp.status_code == 422


def test_agent_create_tasks_false_does_not_create(client: TestClient) -> None:
    company_id = _create_company(client)
    _create_job(client, company_id)
    _create_resume(client)

    with patch("src.agent.react_loop.chat_completion", return_value=FINAL_ANSWER):
        resp = client.post(
            f"{BASE}/agent/chat",
            json={
                "job_id": 1,
                "resume_id": 1,
                "message": "生成学习计划",
                "create_tasks": False,
            },
        )

    assert resp.status_code == 200
    # Verify no tasks were created
    tasks_resp = client.get(f"{BASE}/study-tasks")
    assert len(tasks_resp.json()) == 0


def test_agent_max_iterations_stops(client: TestClient) -> None:
    company_id = _create_company(client)
    _create_job(client, company_id)
    _create_resume(client)

    tool_call = json.dumps(
        {
            "type": "tool_call",
            "reasoning_summary": "需要更多信息",
            "tool": "get_job_requirements",
            "arguments": {"job_id": 1},
        }
    )
    # Return tool_call 6 times → should stop at iteration 5
    responses = [tool_call] * 6

    with patch(
        "src.agent.react_loop.chat_completion",
        side_effect=responses,
    ):
        resp = client.post(
            f"{BASE}/agent/chat",
            json={"job_id": 1, "resume_id": 1, "message": "分析"},
        )

    assert resp.status_code == 200
    assert resp.json()["iterations"] <= 5


def test_agent_invalid_tool_rejected(client: TestClient) -> None:
    company_id = _create_company(client)
    _create_job(client, company_id)
    _create_resume(client)

    invalid_tool = json.dumps(
        {
            "type": "tool_call",
            "reasoning_summary": "try invalid",
            "tool": "delete_all_data",
            "arguments": {},
        }
    )

    with patch(
        "src.agent.react_loop.chat_completion",
        side_effect=[invalid_tool, FINAL_ANSWER],
    ):
        resp = client.post(
            f"{BASE}/agent/chat",
            json={"job_id": 1, "resume_id": 1, "message": "hack"},
        )

    assert resp.status_code == 200
