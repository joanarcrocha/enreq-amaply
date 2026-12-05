from fastapi.testclient import TestClient

from amaply_api.main import app


def test_openapi_lists_every_story_module():
    with TestClient(app) as client:
        paths = client.get("/openapi.json").json()["paths"]
    for path in ("/api/auth/login", "/api/catalogue", "/api/periods", "/api/offers",
                 "/api/subscriptions", "/api/billing", "/api/deliveries", "/api/kpis"):
        assert path in paths


def test_protected_endpoint_requires_token():
    with TestClient(app) as client:
        assert client.get("/api/catalogue").status_code == 401
