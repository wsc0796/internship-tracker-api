from fastapi.testclient import TestClient

BASE = "/api/v1"


def test_create_resume_success(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/resumes",
        json={
            "name": "后端实习简历",
            "content": "熟练掌握Python和FastAPI框架，有苍穹外卖项目经验",
            "skills": "Python,FastAPI,MySQL,Redis",
        },
    )

    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 1
    assert data["name"] == "后端实习简历"
    assert data["skills"] == "Python,FastAPI,MySQL,Redis"


def test_create_resume_empty_name_422(client: TestClient) -> None:
    resp = client.post(f"{BASE}/resumes", json={"name": "   "})
    assert resp.status_code == 422


def test_get_resume_by_id(client: TestClient) -> None:
    client.post(f"{BASE}/resumes", json={"name": "后端实习简历"})

    resp = client.get(f"{BASE}/resumes/1")
    assert resp.status_code == 200
    assert resp.json()["name"] == "后端实习简历"


def test_get_resume_not_found_404(client: TestClient) -> None:
    resp = client.get(f"{BASE}/resumes/999")
    assert resp.status_code == 404


def test_list_resumes(client: TestClient) -> None:
    client.post(f"{BASE}/resumes", json={"name": "简历A"})
    client.post(f"{BASE}/resumes", json={"name": "简历B"})

    resp = client.get(f"{BASE}/resumes")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_list_resumes_pagination(client: TestClient) -> None:
    for i in range(5):
        client.post(f"{BASE}/resumes", json={"name": f"简历{i}"})

    resp = client.get(f"{BASE}/resumes?limit=2&offset=0")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_update_resume(client: TestClient) -> None:
    client.post(f"{BASE}/resumes", json={"name": "后端实习简历"})

    resp = client.put(
        f"{BASE}/resumes/1",
        json={"name": "高级后端简历", "skills": "Python,FastAPI,Docker"},
    )

    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "高级后端简历"
    assert data["skills"] == "Python,FastAPI,Docker"


def test_delete_resume(client: TestClient) -> None:
    client.post(f"{BASE}/resumes", json={"name": "后端实习简历"})

    delete_resp = client.delete(f"{BASE}/resumes/1")
    get_resp = client.get(f"{BASE}/resumes/1")

    assert delete_resp.status_code == 204
    assert get_resp.status_code == 404


def test_delete_resume_not_found_404(client: TestClient) -> None:
    resp = client.delete(f"{BASE}/resumes/999")
    assert resp.status_code == 404
