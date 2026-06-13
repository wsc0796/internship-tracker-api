from fastapi.testclient import TestClient

BASE = "/api/v1"


def _create_company(client: TestClient, name: str = "字节跳动") -> int:
    resp = client.post(f"{BASE}/companies", json={"name": name})
    assert resp.status_code == 201
    return resp.json()["id"]


def test_create_job_success(client: TestClient) -> None:
    company_id = _create_company(client)

    resp = client.post(
        f"{BASE}/jobs",
        json={
            "company_id": company_id,
            "title": "后端实习生",
            "city": "北京",
            "job_type": "实习",
            "salary_range": "400-500/天",
            "jd_text": "负责后端API开发",
            "requirements": "熟悉Python和FastAPI",
            "tech_stack": "Python,FastAPI,MySQL",
            "source_url": "https://zhaopin.com/j/1",
        },
    )

    assert resp.status_code == 201
    job = resp.json()
    assert job["id"] == 1
    assert job["company_id"] == company_id
    assert job["title"] == "后端实习生"
    assert job["tech_stack"] == "Python,FastAPI,MySQL"


def test_create_job_company_not_found_404(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/jobs",
        json={"company_id": 999, "title": "后端实习生"},
    )
    assert resp.status_code == 404


def test_create_job_duplicate_title_409(client: TestClient) -> None:
    company_id = _create_company(client)

    client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "后端实习生"},
    )
    resp = client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "后端实习生"},
    )

    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "DUPLICATE_JOB_TITLE"


def test_create_job_empty_title_422(client: TestClient) -> None:
    company_id = _create_company(client)

    resp = client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "   "},
    )

    assert resp.status_code == 422


def test_get_job_by_id(client: TestClient) -> None:
    company_id = _create_company(client)
    client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "后端实习生"},
    )

    resp = client.get(f"{BASE}/jobs/1")

    assert resp.status_code == 200
    assert resp.json()["title"] == "后端实习生"


def test_get_job_not_found_404(client: TestClient) -> None:
    resp = client.get(f"{BASE}/jobs/999")
    assert resp.status_code == 404


def test_list_jobs_filter_by_company(client: TestClient) -> None:
    c1 = _create_company(client, "字节跳动")
    c2 = _create_company(client, "腾讯")

    client.post(f"{BASE}/jobs", json={"company_id": c1, "title": "后端实习生"})
    client.post(f"{BASE}/jobs", json={"company_id": c2, "title": "前端实习生"})

    resp = client.get(f"{BASE}/jobs?company_id={c1}")

    assert resp.status_code == 200
    jobs = resp.json()
    assert len(jobs) == 1
    assert jobs[0]["title"] == "后端实习生"


def test_list_jobs_filter_by_tech_stack(client: TestClient) -> None:
    company_id = _create_company(client)

    client.post(
        f"{BASE}/jobs",
        json={
            "company_id": company_id,
            "title": "后端实习生",
            "tech_stack": "Python,FastAPI",
        },
    )
    client.post(
        f"{BASE}/jobs",
        json={
            "company_id": company_id,
            "title": "前端实习生",
            "tech_stack": "React,TypeScript",
        },
    )

    resp = client.get(f"{BASE}/jobs?tech_stack=Python")

    assert resp.status_code == 200
    jobs = resp.json()
    assert len(jobs) == 1
    assert jobs[0]["title"] == "后端实习生"


def test_list_jobs_pagination(client: TestClient) -> None:
    company_id = _create_company(client)
    for i in range(5):
        client.post(
            f"{BASE}/jobs",
            json={"company_id": company_id, "title": f"岗位{i}"},
        )

    resp = client.get(f"{BASE}/jobs?limit=3&offset=0")
    assert resp.status_code == 200
    assert len(resp.json()) == 3


def test_update_job(client: TestClient) -> None:
    company_id = _create_company(client)
    client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "后端实习生"},
    )

    resp = client.put(
        f"{BASE}/jobs/1",
        json={"title": "高级后端实习生", "city": "上海"},
    )

    assert resp.status_code == 200
    job = resp.json()
    assert job["title"] == "高级后端实习生"
    assert job["city"] == "上海"


def test_delete_job(client: TestClient) -> None:
    company_id = _create_company(client)
    client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "后端实习生"},
    )

    delete_resp = client.delete(f"{BASE}/jobs/1")
    get_resp = client.get(f"{BASE}/jobs/1")

    assert delete_resp.status_code == 204
    assert get_resp.status_code == 404


def test_delete_job_with_applications_409(client: TestClient) -> None:
    company_id = _create_company(client)
    client.post(
        f"{BASE}/jobs",
        json={"company_id": company_id, "title": "后端实习生"},
    )
    client.post(f"{BASE}/applications", json={"job_id": 1})

    resp = client.delete(f"{BASE}/jobs/1")

    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "JOB_HAS_APPLICATIONS"
