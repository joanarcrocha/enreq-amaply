"""Shared test setup for the US2, US4 and US5 API tests: an in-memory Mongo-compatible database
(mongomock-motor, as in the US1/US6 tests), the routers wired into a small app, and helpers
to seed users, periods and offers. Nothing here touches a real database."""
import asyncio
from datetime import date

from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

from amaply_api.deps import current_user
from amaply_api.routers import billing, deliveries, periods, subscriptions
from amaply_api.schemas import UserPublic
from amaply_api.services import notifications as notification_service

AMAP, OTHER_AMAP = "amap-1", "amap-2"
TODAY = date(2027, 1, 10)  # inside PERIOD (2027-01-04 .. 2027-03-26)
PERIOD = {"name": "Winter", "start_date": "2027-01-04", "end_date": "2027-03-26"}


class Env:
    def __init__(self, monkeypatch):
        self.db = AsyncMongoMockClient().rodrigo
        for module in (billing, deliveries, periods, subscriptions, notification_service):
            monkeypatch.setattr(module, "get_db", lambda: self.db)
        monkeypatch.setattr(subscriptions, "today", lambda: TODAY)
        self.app = FastAPI()
        self.app.include_router(periods.router, prefix="/api")
        self.app.include_router(subscriptions.router, prefix="/api")
        self.app.include_router(deliveries.router, prefix="/api")
        self.app.include_router(billing.router, prefix="/api")
        self.user = None
        self.app.dependency_overrides[current_user] = lambda: self.user
        self.client = TestClient(self.app)

    def run(self, coroutine):
        return asyncio.run(coroutine)

    def add_user(self, role, name, amap=AMAP):
        result = self.run(self.db.users.insert_one(
            {"name": name, "email": f"{name.lower()}@example.com", "role": role, "amap_id": amap}))
        return str(result.inserted_id)

    def login(self, role, uid, name="Test", amap=AMAP):
        self.user = UserPublic(id=uid, name=name, email="t@example.com", role=role, amap_id=amap)

    def add_period(self, amap=AMAP, **over):
        doc = {"amap_id": amap, "delivery_dates": ["2027-01-15", "2027-01-29"], **PERIOD, **over}
        return str(self.run(self.db.periods.insert_one(doc)).inserted_id)

    def add_offer(self, period_id, producer_id, amap=AMAP, offer_id="offer-1", **over):
        doc = {
            "_id": offer_id, "amap_id": amap, "producer_id": producer_id, "period_id": period_id,
            "status": "published", "collection_point": "Porto",
            "items": [
                {"product_id": "carrots", "product_name": "Carrots", "unit": "kg",
                 "unit_price": {"amount": "2.50", "currency": "EUR"}, "delivery_dates": ["2027-01-15", "2027-01-29"]},
                {"product_id": "eggs", "product_name": "Eggs", "unit": "unit",
                 "unit_price": {"amount": "0.40", "currency": "EUR"}, "delivery_dates": ["2027-01-15"]},
            ],
            "payment_methods": ["mbway", "transfer"], "installment_options": [1, 2], **over,
        }
        self.run(self.db.offers.insert_one(doc))
        return doc

    def count(self, collection, query=None):
        return self.run(getattr(self.db, collection).count_documents(query or {}))


def subscription_body(offer_id="offer-1", **over):
    body = {
        "offer_id": offer_id,
        "lines": [
            {"product_id": "carrots", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "2"},
                                                      {"delivery_date": "2027-01-29", "quantity": "1.5"}]},
            {"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "3"}]},
        ],
        "payment": {"method": "mbway", "installments": 2},
    }
    body.update(over)
    return body
