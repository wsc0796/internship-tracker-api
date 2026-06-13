from fastapi.testclient import TestClient

BASE = "/api/v1"


def test_create_task_success(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/study-tasks",
        json={
            "title": "复习Redis缓存",
            "description": "看缓存穿透、缓存雪崩相关文档",
            "priority": "high",
        },
    )

    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 1
    assert data["title"] == "复习Redis缓存"
    assert data["priority"] == "high"
    assert data["status"] == "todo"
    assert data["created_by"] == "user"


def test_create_task_empty_title_422(client: TestClient) -> None:
    resp = client.post(f"{BASE}/study-tasks", json={"title": "   "})
    assert resp.status_code == 422


def test_get_task_by_id(client: TestClient) -> None:
    client.post(f"{BASE}/study-tasks", json={"title": "复习Redis"})

    resp = client.get(f"{BASE}/study-tasks/1")
    assert resp.status_code == 200
    assert resp.json()["title"] == "复习Redis"


def test_get_task_not_found_404(client: TestClient) -> None:
    resp = client.get(f"{BASE}/study-tasks/999")
    assert resp.status_code == 404


def test_list_tasks_filter_by_status(client: TestClient) -> None:
    client.post(f"{BASE}/study-tasks", json={"title": "任务A"})
    client.post(f"{BASE}/study-tasks", json={"title": "任务B"})

    client.patch(f"{BASE}/study-tasks/1/status", json={"status": "doing"})

    resp = client.get(f"{BASE}/study-tasks?status=doing")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "任务A"


def test_list_tasks_filter_by_priority(client: TestClient) -> None:
    client.post(f"{BASE}/study-tasks", json={"title": "A", "priority": "high"})
    client.post(f"{BASE}/study-tasks", json={"title": "B", "priority": "low"})

    resp = client.get(f"{BASE}/study-tasks?priority=high")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_patch_status_to_done_sets_completed_at(client: TestClient) -> None:
    client.post(f"{BASE}/study-tasks", json={"title": "复习Redis"})

    resp = client.patch(
        f"{BASE}/study-tasks/1/status",
        json={"status": "done"},
    )

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "done"
    assert data["completed_at"] is not None


def test_delete_task(client: TestClient) -> None:
    client.post(f"{BASE}/study-tasks", json={"title": "复习Redis"})

    delete_resp = client.delete(f"{BASE}/study-tasks/1")
    get_resp = client.get(f"{BASE}/study-tasks/1")

    assert delete_resp.status_code == 204
    assert get_resp.status_code == 404
