from fastapi.testclient import TestClient


def test_cors_headers_present_on_options(client: TestClient) -> None:
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code in (200, 204, 405)
    assert "access-control-allow-origin" in response.headers
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_allowlisted_origin(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": "http://localhost:5173"})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_disallowed_origin_blocked(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": "https://evil.com"})

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
