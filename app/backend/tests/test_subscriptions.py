"""S1-US4: subscribing to an offer, and the allocation contract consumed by US6."""
from datetime import date

import pytest

from amaply_api.delivery_models import Allocation
from amaply_api.routers import subscriptions
from amaply_api.schemas import Role
from support_rodrigo import AMAP, OTHER_AMAP, Env, subscription_body


@pytest.fixture
def env(monkeypatch):
    e = Env(monkeypatch)
    e.producer = e.add_user("producer", "Paulo")
    e.clara = e.add_user("coproducer", "Clara")
    e.period = e.add_period()
    e.offer = e.add_offer(e.period, e.producer)
    e.login(Role.coproducer, e.clara, "Clara")
    return e


def subscribe(env, **over):
    return env.client.post("/api/subscriptions", json=subscription_body(**over))


def test_subscribing_saves_the_subscription_with_total_and_payment_choice(env):
    r = subscribe(env)
    assert r.status_code == 201
    body = r.json()
    assert body["total_amount"] == "9.95"  # 2*2.50 + 1.5*2.50 + 3*0.40
    assert body["payment"] == {"method": "mbway", "installments": 2}
    assert body["id"] == f"offer-1:{env.clara}"
    assert [d["amount"] for d in body["lines"][0]["deliveries"]] == ["5.00", "3.75"]


def test_one_allocation_per_product_and_date_following_the_us6_contract(env):
    subscribe(env)
    docs = env.run(env.db.subscription_allocations.find().to_list(20))
    assert len(docs) == 3
    for doc in docs:  # each stored document must be a valid US6 Allocation
        a = Allocation(**{k: v for k, v in doc.items() if k != "_id"}, id=doc["_id"])
        assert a.producer_id == env.producer and a.coproducer_id == env.clara
        assert a.collection_point == "Porto" and a.status == "active"
        assert a.period_id == env.period and a.offer_id == "offer-1"
    carrot = next(d for d in docs if d["product_id"] == "carrots" and d["delivery_date"] == "2027-01-29")
    assert carrot["expected_quantity"] == "1.5"
    assert carrot["agreed_unit_price"] == {"amount": "2.50", "currency": "EUR"}


def test_price_is_a_snapshot_of_the_offer_at_subscription_time(env):
    subscribe(env)
    env.run(env.db.offers.update_one({"_id": "offer-1"}, {"$set": {"items.0.unit_price.amount": "9.99"}}))
    doc = env.run(env.db.subscription_allocations.find_one({"product_id": "carrots"}))
    assert doc["agreed_unit_price"]["amount"] == "2.50"


def test_a_co_producer_cannot_subscribe_twice_to_the_same_offer(env):
    assert subscribe(env).status_code == 201
    r = subscribe(env)
    assert r.status_code == 409 and r.json()["detail"] == "already_subscribed"
    assert env.count("subscriptions") == 1 and env.count("subscription_allocations") == 3


def test_two_co_producers_can_subscribe_to_the_same_offer(env):
    assert subscribe(env).status_code == 201
    other = env.add_user("coproducer", "Carlos")
    env.login(Role.coproducer, other, "Carlos")
    assert subscribe(env).status_code == 201
    assert env.count("subscription_allocations") == 6


@pytest.mark.parametrize("role", [Role.producer, Role.coordinator])
def test_only_co_producers_can_subscribe(env, role):
    env.login(role, "x")
    assert subscribe(env).status_code == 403
    assert env.count("subscriptions") == 0


@pytest.mark.parametrize("mutation,code", [
    ({"lines": [{"product_id": "tomatoes", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "1"}]}]},
     "product_not_in_offer"),
    ({"lines": [{"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-29", "quantity": "1"}]}]},
     "date_not_offered"),
    ({"payment": {"method": "bitcoin", "installments": 1}}, "payment_method_not_offered"),
    ({"payment": {"method": "mbway", "installments": 5}}, "installments_not_offered"),
    ({"lines": [{"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "1"}]},
                {"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "1"}]}]},
     "duplicate_product"),
    ({"lines": [{"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "1"},
                                                       {"delivery_date": "2027-01-15", "quantity": "2"}]}]},
     "duplicate_date"),
])
def test_invalid_choices_are_rejected_and_nothing_is_stored(env, mutation, code):
    r = subscribe(env, **mutation)
    assert r.status_code == 422 and r.json()["detail"] == code
    assert env.count("subscriptions") == 0 and env.count("subscription_allocations") == 0


@pytest.mark.parametrize("quantity", ["0", "-1", "1.2345", "abc"])
def test_quantities_must_be_positive_with_at_most_three_decimals(env, quantity):
    line = {"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-15", "quantity": quantity}]}
    assert subscribe(env, lines=[line]).status_code == 422
    assert env.count("subscriptions") == 0


def test_at_least_one_line_is_required(env):
    assert subscribe(env, lines=[]).status_code == 422


@pytest.mark.parametrize("today,code", [(date(2027, 1, 3), "period_not_open"), (date(2027, 3, 27), "period_closed")])
def test_subscriptions_are_only_accepted_while_the_period_is_open(env, monkeypatch, today, code):
    monkeypatch.setattr(subscriptions, "today", lambda: today)
    r = subscribe(env)
    assert r.status_code == 409 and r.json()["detail"] == code
    assert env.count("subscriptions") == 0


def test_offers_of_other_amaps_or_unpublished_offers_are_not_found(env):
    other_period = env.add_period(OTHER_AMAP)
    env.add_offer(other_period, env.producer, OTHER_AMAP, "offer-other")
    env.add_offer(env.period, env.producer, AMAP, "offer-draft", status="draft")
    assert subscribe(env, offer_id="offer-other").status_code == 404
    assert subscribe(env, offer_id="offer-draft").status_code == 404
    assert subscribe(env, offer_id="missing").status_code == 404


def test_list_shows_own_subscriptions_to_the_co_producer_and_all_to_the_coordinator(env):
    subscribe(env)
    other = env.add_user("coproducer", "Carlos")
    env.login(Role.coproducer, other, "Carlos")
    subscribe(env)
    assert len(env.client.get("/api/subscriptions").json()) == 1
    env.login(Role.coordinator, "coord")
    assert len(env.client.get("/api/subscriptions").json()) == 2
    env.login(Role.coordinator, "coord2", amap=OTHER_AMAP)
    assert env.client.get("/api/subscriptions").json() == []
    env.login(Role.producer, "p")
    assert env.client.get("/api/subscriptions").status_code == 403


def test_available_offers_report_whether_the_period_is_open_and_if_already_subscribed(env):
    first = env.client.get("/api/subscriptions/available-offers").json()
    assert len(first) == 1 and first[0]["period"]["open"] is True and first[0]["subscription_id"] is None
    subscribe(env)
    again = env.client.get("/api/subscriptions/available-offers").json()
    assert again[0]["subscription_id"] == f"offer-1:{env.clara}"
    assert again[0]["offer"]["id"] == "offer-1"


def test_the_producer_can_record_a_delivery_on_a_subscription_commitment(env):
    """End to end with US6: the allocation published here is accepted by the delivery endpoint."""
    subscribe(env)
    allocation_id = f"offer-1:{env.clara}:eggs:2027-01-15"
    env.login(Role.producer, env.producer, "Paulo")
    r = env.client.put(f"/api/deliveries/{allocation_id}", json={"actual_quantity": "3", "resolution": None})
    assert r.status_code == 201
    assert r.json()["expected_quantity"] == "3" and r.json()["delta_quantity"] == "0"
