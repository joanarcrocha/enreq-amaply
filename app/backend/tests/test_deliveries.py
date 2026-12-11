import asyncio
from copy import deepcopy
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from amaply_api.deps import current_user
from amaply_api.routers import deliveries
from amaply_api.schemas import UserPublic


@pytest.fixture
def client(monkeypatch):
    database = AsyncMongoMockClient().us6
    monkeypatch.setattr(deliveries, "get_db", lambda: database)
    app = FastAPI()
    app.include_router(deliveries.router, prefix="/api")
    app.state.db = database
    app.state.user = UserPublic(id="p1", name="Producer", email="p@example.com", role="producer", amap_id="a1")
    app.dependency_overrides[current_user] = lambda: app.state.user
    source = {"_id": "allocation-1", "amap_id": "a1", "producer_id": "p1", "coproducer_id": "c1",
        "coproducer_name": "Consumer", "subscription_id": "s1", "offer_id": "o1", "period_id": "period1",
        "product_id": "carrots", "product_name": "Carrots", "delivery_date": "2026-12-01",
        "collection_point": "Porto", "unit": "kg", "expected_quantity": "2.5", "status": "active",
        "agreed_unit_price": {"amount": "2.35", "currency": "EUR"}}
    app.state.source = source
    asyncio.run(database.subscription_allocations.insert_one(deepcopy(source)))
    with TestClient(app) as c:
        yield c


def put(client, actual="2.5", resolution=None, **extra):
    return client.put("/api/deliveries/allocation-1", json={"actual_quantity": actual, "resolution": resolution, **extra})


def test_unrecorded_is_distinct_from_zero_and_commitment_preserved(client):
    assert client.get("/api/deliveries").json()["items"][0]["record"] is None
    result = put(client, "0", {"kind": "credit"})
    assert result.status_code == 201
    assert result.json()["expected_quantity"] == "2.5"
    assert result.json()["actual_quantity"] == "0"
    assert result.json()["delta_quantity"] == "-2.5"
    assert result.json()["resolution_status"] == "pending"
    assert result.json()["notification_pending"] is False
    assert client.get("/api/deliveries").json()["totals"][0]["unrecorded_count"] == 0
    assert asyncio.run(client.app.state.db.subscription_allocations.find_one({"_id": "allocation-1"}))["expected_quantity"] == "2.5"


@pytest.mark.parametrize("actual,delta", [("2.5", "0.0"), ("3.125", "0.625")])
def test_exact_and_surplus_quantities_no_financial_actions(client, actual, delta):
    saved = put(client, actual).json()
    assert saved["delta_quantity"] == delta
    assert saved["resolution"] is None
    assert saved["resolution_status"] is None
    assert saved["agreed_unit_price"] == {"amount": "2.35", "currency": "EUR"}
    assert asyncio.run(client.app.state.db.notifications.count_documents({})) == 1
    assert asyncio.run(client.app.state.db.payments.count_documents({})) == 0


def test_idempotent_repeat_and_conflicting_record(client):
    first = put(client, note="Harvest").json()
    repeat = put(client, note="Harvest")
    assert repeat.status_code == 200
    assert repeat.json() == first
    assert put(client, "3").status_code == 409
    assert asyncio.run(client.app.state.db.deliveries.count_documents({})) == 1
    assert asyncio.run(client.app.state.db.notifications.count_documents({})) == 1


@pytest.mark.parametrize("kind", ["refund", "credit", "replacement"])
def test_shortage_resolutions_and_notification_target(client, kind):
    asyncio.run(client.app.state.db.products.insert_one({"_id": "replacement", "producer_id": "p1", "amap_id": "a1"}))
    resolution = {"kind": kind}
    if kind == "replacement":
        resolution["replacement_product_id"] = "replacement"
    saved = put(client, "1.25", resolution)
    assert saved.status_code == 201
    notification = asyncio.run(client.app.state.db.notifications.find_one({}))
    assert notification["user_id"] == "c1"
    assert notification["message_key"] == "delivery" + kind.title()
    assert saved.json()["resolution_status"] == "pending"


@pytest.mark.parametrize("actual,resolution", [("1", None), ("3", {"kind": "credit"}),
    ("1", {"kind": "replacement"}), ("1", {"kind": "replacement", "replacement_product_id": "missing"}),
    ("1", {"kind": "credit", "replacement_product_id": "anything"}), ("-1", None),
    ("NaN", None), ("1.1234", {"kind": "credit"})])
def test_invalid_quantities_and_resolutions(client, actual, resolution):
    assert put(client, actual, resolution).status_code == 422
    assert asyncio.run(client.app.state.db.deliveries.count_documents({})) == 0


def test_client_cannot_replace_expected_quantity_or_owner(client):
    assert put(client, expected_quantity="1").status_code == 422
    assert put(client, producer_id="other").status_code == 422


@pytest.mark.parametrize("field,value", [("id", "other"), ("amap_id", "other")])
def test_ownership_on_both_read_and_record(client, field, value):
    setattr(client.app.state.user, field, value)
    assert client.get("/api/deliveries").json()["items"] == []
    assert put(client).status_code == 404


@pytest.mark.parametrize("role", ["coordinator", "coproducer"])
def test_role_restrictions(client, role):
    client.app.state.user.role = role
    assert client.get("/api/deliveries").status_code == 403
    assert put(client).status_code == 403


def test_authentication_required(client):
    client.app.dependency_overrides.clear()
    assert client.get("/api/deliveries").status_code == 401
    assert put(client).status_code == 401


def test_cancelled_and_missing_allocations(client):
    asyncio.run(client.app.state.db.subscription_allocations.update_one({"_id": "allocation-1"}, {"$set": {"status": "cancelled"}}))
    assert client.get("/api/deliveries").json()["items"] == []
    assert put(client).status_code == 404
    assert client.put("/api/deliveries/missing", json={"actual_quantity": "1"}).status_code == 404


def test_filtered_compatible_totals(client):
    db = client.app.state.db
    source = client.app.state.source
    for i, patch in enumerate([{}, {"unit": "unit"}, {"offer_id": "o2"}, {"delivery_date": "2026-12-02"}, {"collection_point": "Other"}]):
        asyncio.run(db.subscription_allocations.insert_one({**source, "_id": str(i), **patch}))
    assert len(client.get("/api/deliveries").json()["totals"]) == 5
    totals = client.get("/api/deliveries?delivery_date=2026-12-01&period_id=period1").json()["totals"]
    assert len(totals) == 4
    first = next(t for t in totals if t["unit"] == "kg" and t["offer_id"] == "o1" and t["collection_point"] == "Porto")
    assert first["expected_quantity"] == "5.0"
    assert first["unrecorded_count"] == 2
    assert client.get("/api/deliveries?delivery_date=invalid").status_code == 422
    assert client.get("/api/deliveries?period_id=missing").json()["items"] == []


def test_outbox_retry_after_notification_failure(client, monkeypatch):
    db = client.app.state.db
    class BrokenNotifications:
        async def update_one(self, *args, **kwargs):
            raise RuntimeError("temporary failure")
    monkeypatch.setattr(deliveries, "get_db", lambda: SimpleNamespace(
        subscription_allocations=db.subscription_allocations, deliveries=db.deliveries,
        notifications=BrokenNotifications()))
    result = put(client)
    assert result.status_code == 201
    assert result.json()["notification_pending"] is True
    monkeypatch.setattr(deliveries, "get_db", lambda: db)
    assert put(client).json()["notification_pending"] is False
    assert put(client).status_code == 200
    assert asyncio.run(db.notifications.count_documents({})) == 1


def test_worker_retries_pending_notification(client, monkeypatch):
    db = client.app.state.db
    put(client)
    asyncio.run(db.deliveries.update_one({"_id": "allocation-1"}, {"$set": {"notification_pending": True}}))
    async def stop_after_iteration(delay):
        assert delay == 30
        raise asyncio.CancelledError()
    monkeypatch.setattr(deliveries.asyncio, "sleep", stop_after_iteration)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(deliveries.retry_notifications())
    assert asyncio.run(db.deliveries.find_one({"_id": "allocation-1"}))["notification_pending"] is False
    assert asyncio.run(db.notifications.count_documents({})) == 1


def test_foreign_replacement_is_rejected(client):
    asyncio.run(client.app.state.db.products.insert_one({"_id": "foreign", "producer_id": "other", "amap_id": "a1"}))
    assert put(client, "1", {"kind": "replacement", "replacement_product_id": "foreign"}).status_code == 422


def test_saved_request_retry_after_cancellation_does_not_duplicate(client):
    put(client)
    asyncio.run(client.app.state.db.subscription_allocations.update_one({"_id": "allocation-1"}, {"$set": {"status": "cancelled"}}))
    assert put(client).status_code == 200
    assert asyncio.run(client.app.state.db.deliveries.count_documents({})) == 1
