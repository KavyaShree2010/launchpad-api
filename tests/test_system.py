import pytest

from app import create_app


def test_health_ok(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["database"] == "ok"


def test_index_and_docs(client):
    assert client.get("/").get_json()["name"] == "LaunchPad API"
    assert client.get("/docs").status_code == 200
    assert b"openapi" in client.get("/openapi.yaml").data


def test_unknown_route_returns_json_404(client):
    res = client.get("/nope")
    assert res.status_code == 404
    assert res.get_json()["error"]["code"] == "not_found"


def test_production_refuses_to_start_without_secrets(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="Missing required environment variables"):
        create_app("production")
