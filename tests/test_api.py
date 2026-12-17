from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import load_json, load_text


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "briefcheck"
    assert "python" in data


def test_evaluate_endpoint_pass(client: TestClient) -> None:
    payload = {
        "brief": load_json("briefs/pass-brief.json"),
        "asset_text": load_text("assets/pass-ad.txt"),
    }
    response = client.post("/api/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "PASS"
    assert data["score"] >= 85


def test_evaluate_via_example_paths(client: TestClient) -> None:
    payload = {
        "brief_path": "briefs/pass-brief.json",
        "asset_path": "assets/pass-ad.txt",
    }
    response = client.post("/api/evaluate", json=payload)
    assert response.status_code == 200
    assert response.json()["verdict"] == "PASS"


def test_evaluate_validation_error(client: TestClient) -> None:
    response = client.post("/api/evaluate", json={})
    assert response.status_code == 422
    data = response.json()
    assert data["error"] == "validation_error"


def test_not_found(client: TestClient) -> None:
    response = client.get("/missing")
    assert response.status_code == 404


def test_home_renders_html(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "BriefCheck" in response.text
    assert "<form" in response.text


def test_openapi_docs_and_yaml(client: TestClient) -> None:
    docs = client.get("/docs")
    assert docs.status_code == 200

    yaml_resp = client.get("/openapi.yaml")
    assert yaml_resp.status_code == 200
    assert "BriefCheck" in yaml_resp.text or "briefcheck" in yaml_resp.text.lower()
