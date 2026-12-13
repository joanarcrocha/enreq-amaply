"""S1-US2: subscription periods. Business rules are pure; the API tests use an in-memory
Mongo-compatible database (mongomock-motor, pip install mongomock-motor), never a real one."""
import asyncio
from datetime import date

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient
from pydantic import ValidationError

from amaply_api.deps import current_user
from amaply_api.routers import periods
from amaply_api.schemas import Role, UserPublic
from amaply_api.services import notifications as notification_service

AMAP, OTHER_AMAP = "amap-1", "amap-2"


def valid(**over):
    data = {"name": "Spring", "start_date": "2027-01-04", "end_date": "2027-03-26",
            "delivery_dates": ["2027-01-15", "2027-02-15"]}
    data.update(over)
    return data


def test_valid_period_is_accepted():
    assert periods.PeriodIn(**valid()).delivery_dates == [date(2027, 1, 15), date(2027, 2, 15)]


@pytest.mark.parametrize("over", [
    {"end_date": "2027-01-04"}, {"end_date": "2026-12-01"}, {"delivery_dates": []},
    {"delivery_dates": ["2027-01-15", "2027-01-15"]}, {"delivery_dates": ["2027-01-03"]},
    {"delivery_dates": ["2027-03-27"]}, {"name": "   "},
])
def test_invalid_periods_are_rejected(over):
    with pytest.raises(ValidationError):
        periods.PeriodIn(**valid(**over))


def test_delivery_on_the_boundaries_is_allowed():
    periods.PeriodIn(**valid(delivery_dates=["2027-01-04", "2027-03-26"]))


class Env:
    def __init__(self, monkeypatch):
        self.db = AsyncMongoMockClient().us2
        for module in (periods, notification_service):
            monkeypatch.setattr(module, "get_db", lambda: self.db)
        app = FastAPI()
        app.include_router(periods.router, prefix="/api")
        self.user = None
        app.dependency_overrides[current_user] = lambda: self.user
        self.client = TestClient(app)

    def run(self, coroutine):
        return asyncio.run(coroutine)

    def login(self, role, uid="u1", amap=AMAP):
        self.user = UserPublic(id=uid, name="T", email="t@example.com", role=role, amap_id=amap)

    def add_user(self, role, name, amap=AMAP):
        doc = {"name": name, "email": f"{name.lower()}@example.com", "role": role, "amap_id": amap}
        return str(self.run(self.db.users.insert_one(doc)).inserted_id)

    def count(self, collection):
        return self.run(getattr(self.db, collection).count_documents({}))


@pytest.fixture
def env(monkeypatch):
    return Env(monkeypatch)


def test_creating_a_period_notifies_only_producers_of_the_same_amap(env):
    producer = env.add_user("producer", "Paulo")
    env.add_user("producer", "Other", OTHER_AMAP)
    env.add_user("coproducer", "Clara")
    env.login(Role.coordinator)
    r = env.client.post("/api/periods", json=valid())
    assert r.status_code == 201 and r.json()["notified_producers"] == 1
    notes = env.run(env.db.notifications.find().to_list(10))
    assert len(notes) == 1 and notes[0]["user_id"] == producer
    assert notes[0]["message_key"] == "period_opened" and notes[0]["params"] == {"name": "Spring"}


def test_the_amap_comes_from_the_user_not_from_the_body(env):
    env.login(Role.coordinator)
    env.client.post("/api/periods", json=valid())
    assert env.run(env.db.periods.find_one())["amap_id"] == AMAP


def test_invalid_period_returns_422_and_stores_nothing(env):
    env.login(Role.coordinator)
    assert env.client.post("/api/periods", json=valid(end_date="2026-12-01")).status_code == 422
    assert env.count("periods") == 0 and env.count("notifications") == 0


@pytest.mark.parametrize("role", [Role.producer, Role.coproducer])
def test_only_the_coordinator_can_create(env, role):
    env.login(role)
    assert env.client.post("/api/periods", json=valid()).status_code == 403
    assert env.count("periods") == 0


def test_periods_are_isolated_per_amap(env):
    env.login(Role.coordinator)
    created = env.client.post("/api/periods", json=valid()).json()
    env.login(Role.coordinator, "other", OTHER_AMAP)
    assert env.client.get("/api/periods").json() == []
    assert env.client.get(f"/api/periods/{created['id']}").status_code == 404
    env.login(Role.producer, "prod", AMAP)
    assert [p["id"] for p in env.client.get("/api/periods").json()] == [created["id"]]


def test_unknown_or_malformed_id_is_404(env):
    env.login(Role.coordinator)
    assert env.client.get("/api/periods/not-an-id").status_code == 404
    assert env.client.get("/api/periods/000000000000000000000000").status_code == 404
