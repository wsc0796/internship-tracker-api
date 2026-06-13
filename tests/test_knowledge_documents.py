from fastapi.testclient import TestClient

BASE = "/api/v1"


def test_create_document_success(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/knowledge/documents",
        json={
            "title": "Redis缓存笔记",
            "content": "缓存穿透：查询不存在的数据，请求直接打到数据库。解决方案：缓存空值或布隆过滤器。",
            "source_type": "note",
        },
    )

    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 1
    assert data["title"] == "Redis缓存笔记"
    assert data["source_type"] == "note"


def test_create_document_empty_title_422(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/knowledge/documents",
        json={"title": "   ", "content": "test"},
    )
    assert resp.status_code == 422


def test_get_document_by_id(client: TestClient) -> None:
    client.post(
        f"{BASE}/knowledge/documents",
        json={"title": "Redis", "content": "缓存穿透是..."},
    )

    resp = client.get(f"{BASE}/knowledge/documents/1")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Redis"


def test_get_document_not_found_404(client: TestClient) -> None:
    resp = client.get(f"{BASE}/knowledge/documents/999")
    assert resp.status_code == 404


def test_list_documents_filter_by_source_type(client: TestClient) -> None:
    client.post(
        f"{BASE}/knowledge/documents",
        json={"title": "A", "content": "...", "source_type": "note"},
    )
    client.post(
        f"{BASE}/knowledge/documents",
        json={"title": "B", "content": "...", "source_type": "review"},
    )

    resp = client.get(f"{BASE}/knowledge/documents?source_type=note")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "A"


def test_delete_document(client: TestClient) -> None:
    client.post(
        f"{BASE}/knowledge/documents",
        json={"title": "Redis", "content": "..."},
    )

    delete_resp = client.delete(f"{BASE}/knowledge/documents/1")
    get_resp = client.get(f"{BASE}/knowledge/documents/1")

    assert delete_resp.status_code == 204
    assert get_resp.status_code == 404
