from fastapi.testclient import TestClient

BASE = "/api/v1"


def _create_company(client: TestClient, name: str = "字节跳动") -> int:
    resp = client.post(f"{BASE}/companies", json={"name": name})
    assert resp.status_code == 201
    return resp.json()["id"]


def _create_job(
    client: TestClient,
    company_id: int,
    title: str = "后端实习生",
) -> int:
    resp = client.post(
        f"{BASE}/jobs",
        json={
            "company_id": company_id,
            "title": title,
            "requirements": "熟悉Python和FastAPI",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_create_application_success(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)

    resp = client.post(
        f"{BASE}/applications",
        json={"job_id": job_id, "notes": "已投递，等待回复"},
    )

    assert resp.status_code == 201
    app = resp.json()
    assert app["id"] == 1
    assert app["job_id"] == job_id
    assert app["status"] == "saved"
    assert app["notes"] == "已投递，等待回复"


def test_create_application_job_not_found_404(client: TestClient) -> None:
    resp = client.post(
        f"{BASE}/applications",
        json={"job_id": 999, "notes": "测试"},
    )

    assert resp.status_code == 404


def test_create_application_duplicate_409(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)

    client.post(f"{BASE}/applications", json={"job_id": job_id})
    resp = client.post(f"{BASE}/applications", json={"job_id": job_id})

    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "DUPLICATE_APPLICATION"


def test_patch_status_success(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    client.post(f"{BASE}/applications", json={"job_id": job_id})

    resp = client.patch(
        f"{BASE}/applications/1/status",
        json={"status": "applied"},
    )

    assert resp.status_code == 200
    assert resp.json()["status"] == "applied"


def test_patch_status_rejected_to_closed_success(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    client.post(f"{BASE}/applications", json={"job_id": job_id})

    client.patch(f"{BASE}/applications/1/status", json={"status": "rejected"})
    resp = client.patch(f"{BASE}/applications/1/status", json={"status": "closed"})

    assert resp.status_code == 200
    assert resp.json()["status"] == "closed"


def test_patch_status_closed_cannot_change_422(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    client.post(f"{BASE}/applications", json={"job_id": job_id})

    client.patch(f"{BASE}/applications/1/status", json={"status": "closed"})
    resp = client.patch(f"{BASE}/applications/1/status", json={"status": "applied"})

    assert resp.status_code == 422
    assert resp.json()["detail"]["code"] == "INVALID_STATUS_TRANSITION"


def test_patch_status_same_status_idempotent(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    client.post(f"{BASE}/applications", json={"job_id": job_id})

    resp = client.patch(
        f"{BASE}/applications/1/status",
        json={"status": "saved"},
    )

    assert resp.status_code == 200
    assert resp.json()["status"] == "saved"


def test_patch_status_auto_applied_at(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    client.post(f"{BASE}/applications", json={"job_id": job_id})

    resp = client.patch(
        f"{BASE}/applications/1/status",
        json={"status": "applied"},
    )

    assert resp.status_code == 200
    assert resp.json()["applied_at"] is not None


def test_get_application(client: TestClient) -> None:
    company_id = _create_company(client)
    job_id = _create_job(client, company_id)
    client.post(f"{BASE}/applications", json={"job_id": job_id})

    resp = client.get(f"{BASE}/applications/1")

    assert resp.status_code == 200
    assert resp.json()["job_id"] == job_id
    assert resp.json()["status"] == "saved"


def test_list_applications_filter_by_status(client: TestClient) -> None:
    company_id = _create_company(client)
    j1 = _create_job(client, company_id, "后端")
    j2 = _create_job(client, company_id, "前端")
    client.post(f"{BASE}/applications", json={"job_id": j1})
    client.post(f"{BASE}/applications", json={"job_id": j2})

    client.patch(f"{BASE}/applications/1/status", json={"status": "applied"})

    resp = client.get(f"{BASE}/applications?status=applied")

    assert resp.status_code == 200
    apps = resp.json()
    assert len(apps) == 1
    assert apps[0]["job_id"] == j1
    assert apps[0]["status"] == "applied"


def test_list_applications_pagination(client: TestClient) -> None:
    company_id = _create_company(client)
    for i in range(5):
        job_id = _create_job(client, company_id, f"岗位{i}")
        client.post(f"{BASE}/applications", json={"job_id": job_id})

    resp = client.get(f"{BASE}/applications?limit=3&offset=0")
    assert resp.status_code == 200
    assert len(resp.json()) == 3
