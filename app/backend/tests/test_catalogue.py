"""US1 API behavior with an isolated in-memory Mongo-compatible database."""
from io import BytesIO

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient
from PIL import Image

from amaply_api.deps import current_user
from amaply_api.routers import catalogue
from amaply_api.schemas import UserPublic


@pytest.fixture
def client(monkeypatch, tmp_path):
    database = AsyncMongoMockClient().amaply_test
    monkeypatch.setattr(catalogue, "get_db", lambda: database)
    monkeypatch.setattr(catalogue, "IMAGES", tmp_path)
    app = FastAPI()
    app.include_router(catalogue.router, prefix="/api")
    app.include_router(catalogue.image_router, prefix="/api")
    app.state.user = UserPublic(id="producer-a", name="A", email="a@example.com", role="producer", amap_id="amap-a")
    app.dependency_overrides[current_user] = lambda: app.state.user
    with TestClient(app) as c:
        yield c


def photo_bytes():
    output = BytesIO()
    Image.new("RGB", (16, 16), "green").save(output, "PNG")
    return output.getvalue()


def product(client, **changes):
    path = client.post("/api/catalogue/images", content=photo_bytes()).json()["image_path"]
    return {"kind": "simple", "name": "Cenouras", "description": "Produção biológica",
            "image_path": path, "delivery_unit": "kg",
            "reference_price": {"amount": "2.35", "currency": "EUR"}, "components": [], **changes}


def create(client, **changes):
    response = client.post("/api/catalogue", json=product(client, **changes))
    assert response.status_code == 201, response.text
    return response.json()


def test_create_list_get_and_partial_edit_preserve_decimals(client):
    saved = create(client)
    assert saved["producer_id"] == "producer-a"
    assert saved["reference_price"]["amount"] == "2.35"
    assert saved["description"] == "Produção biológica"
    assert client.get("/api/catalogue").json()["items"] == [saved]
    assert client.get(f'/api/catalogue/{saved["id"]}').json() == saved
    response = client.patch(f'/api/catalogue/{saved["id"]}', json={"name": "New name", "expected_version": 1})
    assert response.status_code == 200
    assert response.json()["version"] == 2
    assert response.json()["reference_price"] == saved["reference_price"]
    assert client.patch(f'/api/catalogue/{saved["id"]}', json={"name": "Stale", "expected_version": 1}).status_code == 409


@pytest.mark.parametrize("field,value", [("id", "producer-b"), ("amap_id", "amap-b")])
def test_same_amap_other_producer_and_same_producer_other_amap_are_isolated(client, field, value):
    saved = create(client)
    setattr(client.app.state.user, field, value)
    assert client.get("/api/catalogue").json() == {"items": []}
    assert client.get(f'/api/catalogue/{saved["id"]}').status_code == 404
    assert client.patch(f'/api/catalogue/{saved["id"]}', json={"expected_version": 1}).status_code == 404
    component = {"product_id": saved["id"], "quantity": "1.5", "unit": "kg"}
    assert client.post("/api/catalogue", json=product(client, kind="composite", components=[component])).status_code == 422


@pytest.mark.parametrize("role", ["coordinator", "coproducer"])
def test_nonproducers_cannot_access_catalogue_or_upload(client, role):
    client.app.state.user.role = role
    for method, path in [("GET", "/api/catalogue"), ("GET", "/api/catalogue/id"),
                         ("POST", "/api/catalogue"), ("PATCH", "/api/catalogue/id"),
                         ("POST", "/api/catalogue/images")]:
        assert client.request(method, path, json={}).status_code == 403


def test_unauthenticated_requests_rejected(client):
    client.app.dependency_overrides.clear()
    assert client.get("/api/catalogue").status_code == 401
    assert client.post("/api/catalogue/images", content=photo_bytes()).status_code == 401


def test_composite_reference_and_independent_sale(client):
    simple = create(client)
    component = {"product_id": simple["id"], "quantity": "1.125", "unit": "kg"}
    basket = create(client, name="Cabaz", kind="composite", delivery_unit="basket", components=[component])
    assert basket["components"] == [{**component, "quantity_min": None, "quantity_max": None}]
    assert basket["reference_price"]["amount"] == "2.35"  # never summed from components
    assert len(client.get("/api/catalogue").json()["items"]) == 2
    for patch in [{"kind": "composite"}, {"delivery_unit": "unit"}]:
        assert client.patch(f'/api/catalogue/{simple["id"]}', json={**patch, "expected_version": 1}).status_code == 409
    assert client.patch(f'/api/catalogue/{simple["id"]}', json={"name": "Updated", "expected_version": 1}).status_code == 200
    variable = {**component, "quantity": None}
    assert create(client, kind="composite", components=[variable])["components"][0]["quantity"] is None


def test_invalid_component_units_duplicates_nested_and_self_references(client):
    simple = create(client)
    basket = create(client, kind="composite")
    ref = {"product_id": simple["id"], "quantity": "1", "unit": "kg"}
    for refs in [[{**ref, "product_id": "missing"}], [{**ref, "unit": "unit"}],
                 [{**ref, "product_id": basket["id"]}], [ref, ref]]:
        assert client.post("/api/catalogue", json=product(client, kind="composite", components=refs)).status_code == 422
    assert client.patch(f'/api/catalogue/{basket["id"]}', json={"components": [{**ref, "product_id": basket["id"]}], "expected_version": 1}).status_code == 422


@pytest.mark.parametrize("changes", [{"name": "  "}, {"description": ""}, {"producer_id": "spoof"},
    {"reference_price": {"amount": "-1", "currency": "EUR"}},
    {"reference_price": {"amount": "1.001", "currency": "EUR"}},
    {"reference_price": {"amount": "NaN", "currency": "EUR"}},
    {"delivery_unit": "invalid"}, {"image_path": "/api/catalogue-images/../.env"},
    {"image_path": "/api/catalogue-images/.gitkeep"}])
def test_invalid_fields_and_ownership_spoofing(client, changes):
    assert client.post("/api/catalogue", json=product(client, **changes)).status_code == 422


def test_photos_validated_reencoded_and_served(client):
    response = client.post("/api/catalogue/images", content=photo_bytes())
    assert response.status_code == 201
    photo = client.get(response.json()["image_path"])
    assert photo.status_code == 200
    assert photo.headers["content-type"] == "image/webp"
    assert client.post("/api/catalogue/images", content=b"not an image").status_code == 422
    assert client.post("/api/catalogue/images", content=b"x" * (5 * 1024 * 1024 + 1)).status_code == 413


def test_seasonal_basket_ranges_and_edits(client):
    simple = create(client)
    component = {"product_id": simple["id"], "quantity": None,
                 "quantity_min": "0.75", "quantity_max": "1.25", "unit": "kg"}
    basket = create(client, kind="composite", components=[component])
    assert basket["components"] == [component]
    changed = client.patch(f'/api/catalogue/{basket["id"]}', json={"expected_version": 1,
        "components": [{**component, "quantity_min": "1", "quantity_max": "2"}]})
    assert changed.status_code == 200
    assert changed.json()["version"] == 2
    saved = client.get(f'/api/catalogue/{basket["id"]}').json()
    assert saved["components"][0]["quantity_max"] == "2"
    exact = {**component, "quantity": "1.5", "quantity_min": None, "quantity_max": None}
    assert client.patch(f'/api/catalogue/{basket["id"]}', json={"expected_version": 2, "components": [exact]}).status_code == 200


@pytest.mark.parametrize("patch", [{"quantity_min": "2", "quantity_max": "1"},
    {"quantity_min": "1"}, {"quantity_max": "2"},
    {"quantity_min": "0", "quantity_max": "1"},
    {"quantity_min": "-1", "quantity_max": "1"},
    {"quantity_min": "1.1234", "quantity_max": "2"},
    {"quantity_min": "NaN", "quantity_max": "2"},
    {"quantity": "1", "quantity_min": "1", "quantity_max": "2"}])
def test_invalid_component_ranges_rejected(client, patch):
    simple = create(client)
    component = {"product_id": simple["id"], "quantity": None, "unit": "kg", **patch}
    assert client.post("/api/catalogue", json=product(client, kind="composite", components=[component])).status_code == 422
