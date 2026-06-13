import json
from unittest.mock import patch

from fastapi.testclient import TestClient

BASE = "/api/v1"

FAKE_RAG_RESPONSE = json.dumps({"answer": "缓存穿透是查询不存在的数据导致请求绕过缓存直接打到数据库的问题。"})


def _create_doc(
    client: TestClient, title: str, content: str, source_type: str = "note"
) -> int:
    resp = client.post(
        f"{BASE}/knowledge/documents",
        json={"title": title, "content": content, "source_type": source_type},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_rag_answer_returns_answer(client: TestClient) -> None:
    _create_doc(
        client,
        "Redis缓存笔记",
        "缓存穿透：查询不存在的数据，请求绕过缓存直接打到数据库。解决方案：缓存空值。",
    )

    with patch(
        "src.rag.rag_service.chat_completion",
        return_value=FAKE_RAG_RESPONSE,
    ):
        resp = client.post(
            f"{BASE}/rag/answer",
            json={"question": "什么是缓存穿透"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert "缓存穿透" in data["answer"]
    assert len(data["sources"]) >= 1
    assert data["sources"][0]["title"] == "Redis缓存笔记"


def test_rag_answer_empty_question_422(client: TestClient) -> None:
    resp = client.post(f"{BASE}/rag/answer", json={"question": ""})
    assert resp.status_code == 422


def test_rag_answer_no_documents(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/rag/answer",
        json={"question": "什么是缓存穿透"},
    )

    assert resp.status_code == 200
    data = resp.json()
    assert data["sources"] == []
    assert "未找到" in data["answer"]


def test_rag_answer_llm_failure_502(client: TestClient) -> None:
    _create_doc(client, "Redis", "缓存穿透是...")

    with patch(
        "src.rag.rag_service.chat_completion",
        side_effect=Exception("API timeout"),
    ):
        resp = client.post(
            f"{BASE}/rag/answer",
            json={"question": "什么是缓存穿透"},
        )

    assert resp.status_code == 502
