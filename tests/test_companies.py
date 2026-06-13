from fastapi.testclient import TestClient

BASE = "/api/v1"


def test_create_and_get_company(client: TestClient) -> None:
    create_response = client.post(
        f"{BASE}/companies",
        json={
            "name": "华为",
            "industry": "ICT",
            "location": "深圳",
            "website": "https://www.huawei.com",
            "description": "目标技术实习公司",
        },
    )

    assert create_response.status_code == 201
    company = create_response.json()
    assert company["id"] == 1
    assert company["name"] == "华为"

    get_response = client.get(f"{BASE}/companies/1")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "华为"


def test_list_companies(client: TestClient) -> None:
    client.post(f"{BASE}/companies", json={"name": "华为"})
    client.post(f"{BASE}/companies", json={"name": "腾讯"})

    response = client.get(f"{BASE}/companies")

    assert response.status_code == 200
    names = [company["name"] for company in response.json()]
    assert "华为" in names
    assert "腾讯" in names


def test_list_companies_pagination(client: TestClient) -> None:
    for i in range(3):
        client.post(f"{BASE}/companies", json={"name": f"公司{i}"})

    resp = client.get(f"{BASE}/companies?limit=2&offset=0")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_update_company(client: TestClient) -> None:
    client.post(f"{BASE}/companies", json={"name": "华为"})

    response = client.put(
        f"{BASE}/companies/1",
        json={"name": "Huawei", "location": "Shenzhen"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Huawei"
    assert response.json()["location"] == "Shenzhen"


def test_delete_company(client: TestClient) -> None:
    client.post(f"{BASE}/companies", json={"name": "华为"})

    delete_response = client.delete(f"{BASE}/companies/1")
    get_response = client.get(f"{BASE}/companies/1")

    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_delete_company_with_jobs_409(client: TestClient) -> None:
    client.post(f"{BASE}/companies", json={"name": "华为"})
    client.post(f"{BASE}/jobs", json={"company_id": 1, "title": "后端实习生"})

    resp = client.delete(f"{BASE}/companies/1")

    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "COMPANY_HAS_JOBS"


def test_reject_blank_company_name(client: TestClient) -> None:
    response = client.post(f"{BASE}/companies", json={"name": "   "})
    assert response.status_code == 422


def test_reject_duplicate_company_name(client: TestClient) -> None:
    client.post(f"{BASE}/companies", json={"name": "华为"})
    response = client.post(f"{BASE}/companies", json={"name": " 华为 "})
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "DUPLICATE_COMPANY_NAME"


def test_company_not_found(client: TestClient) -> None:
    response = client.get(f"{BASE}/companies/404")
    assert response.status_code == 404
