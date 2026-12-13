"""S1-US5: settlement API (versions, payments, carried balances, scoping) over the in-memory database."""
from datetime import date

import pytest

from amaply_api.routers import subscriptions
from amaply_api.schemas import Role
from support_rodrigo import AMAP, OTHER_AMAP, Env, subscription_body

AS_OF = "2027-02-01"  # after both delivery dates of the default offer


@pytest.fixture
def env(monkeypatch):
    e = Env(monkeypatch)
    e.producer = e.add_user("producer", "Paulo")
    e.clara = e.add_user("coproducer", "Clara")
    e.carlos = e.add_user("coproducer", "Carlos")
    e.period = e.add_period()
    e.add_offer(e.period, e.producer)
    return e


def subscribe_as(env, uid, name, **over):
    env.login(Role.coproducer, uid, name)
    assert env.client.post("/api/subscriptions", json=subscription_body(**over)).status_code == 201


def settle(env, period=None, as_of=AS_OF):
    env.login(Role.coordinator, "coord")
    return env.client.post("/api/billing/settlements", json={"period_id": period or env.period, "as_of": as_of})


def entry(settlement, pid):
    return next(c for c in settlement["coproducers"] if c["party_id"] == pid)


def test_settlement_charges_subscribed_quantities_when_nothing_was_delivered_yet(env):
    subscribe_as(env, env.clara, "Clara")
    r = settle(env)
    assert r.status_code == 201
    s = r.json()
    assert s["version"] == 1 and s["id"] == f"{env.period}:1"
    assert entry(s, env.clara)["amount_payable"] == "9.95" and entry(s, env.clara)["name"] == "Clara"
    assert s["producers"][0]["party_id"] == env.producer and s["producers"][0]["amount_receivable"] == "9.95"
    assert s["summary"]["estimated_lines"] == 3


def test_recorded_deliveries_replace_subscribed_quantities(env):
    subscribe_as(env, env.clara, "Clara")
    env.login(Role.producer, env.producer, "Paulo")
    allocation_id = f"offer-1:{env.clara}:carrots:2027-01-15"
    r = env.client.put(f"/api/deliveries/{allocation_id}",
                       json={"actual_quantity": "1", "resolution": {"kind": "credit", "replacement_product_id": None}})
    assert r.status_code == 201
    s = settle(env).json()
    assert entry(s, env.clara)["charged"] == "7.45"  # 1*2.50 + 1.5*2.50 + 3*0.40
    assert s["summary"]["estimated_lines"] == 2


def test_future_deliveries_are_not_charged_yet(env):
    subscribe_as(env, env.clara, "Clara")
    s = settle(env, as_of="2027-01-20").json()  # 15 Jan has passed, 29 Jan has not
    assert entry(s, env.clara)["charged"] == "6.20"  # 2*2.50 + 3*0.40
    assert s["summary"]["pending_lines"] == 1


def test_payments_reduce_what_is_payable_and_each_calculation_is_a_new_version(env):
    subscribe_as(env, env.clara, "Clara")
    first = settle(env).json()
    env.login(Role.coordinator, "coord")
    p = env.client.post("/api/billing/payments", json={"party_id": env.clara, "period_id": env.period, "amount": "4.95"})
    assert p.status_code == 201 and p.json()["party_role"] == "coproducer"
    second = settle(env).json()
    assert second["version"] == 2 and entry(second, env.clara)["amount_payable"] == "5.00"
    assert entry(first, env.clara)["amount_payable"] == "9.95"  # the first version is untouched
    env.login(Role.coordinator, "coord")
    versions = env.client.get("/api/billing/settlements", params={"period_id": env.period}).json()
    assert [v["version"] for v in versions] == [2, 1]
    assert env.count("settlements") == 2


def test_payout_to_a_producer_reduces_the_amount_receivable(env):
    subscribe_as(env, env.clara, "Clara")
    env.login(Role.coordinator, "coord")
    r = env.client.post("/api/billing/payments", json={"party_id": env.producer, "period_id": env.period, "amount": "5"})
    assert r.json()["party_role"] == "producer"
    s = settle(env).json()
    assert s["producers"][0]["paid"] == "5.00" and s["producers"][0]["amount_receivable"] == "4.95"


def test_balance_is_carried_over_to_the_next_period(env, monkeypatch):
    subscribe_as(env, env.clara, "Clara")
    first = settle(env).json()
    assert entry(first, env.clara)["balance"] == "-9.95"
    # Second period, later in time, with its own offer and subscription.
    period2 = env.add_period(name="Spring", start_date="2027-04-01", end_date="2027-06-30",
                             delivery_dates=["2027-04-15"])
    env.add_offer(period2, env.producer, offer_id="offer-2", items=[
        {"product_id": "carrots", "product_name": "Carrots", "unit": "kg",
         "unit_price": {"amount": "2.00", "currency": "EUR"}, "delivery_dates": ["2027-04-15"]}])
    monkeypatch.setattr(subscriptions, "today", lambda: date(2027, 4, 2))
    env.login(Role.coproducer, env.clara, "Clara")
    body = {"offer_id": "offer-2", "payment": {"method": "mbway", "installments": 1},
            "lines": [{"product_id": "carrots", "deliveries": [{"delivery_date": "2027-04-15", "quantity": "1"}]}]}
    assert env.client.post("/api/subscriptions", json=body).status_code == 201
    second = settle(env, period=period2, as_of="2027-05-01").json()
    c = entry(second, env.clara)
    assert c["carry_in"] == "-9.95" and c["charged"] == "2.00" and c["amount_payable"] == "11.95"
    assert second["previous_settlement_id"] == f"{env.period}:1"
    assert second["producers"][0]["carry_in"] == "9.95" and second["producers"][0]["amount_receivable"] == "11.95"


def test_nothing_to_settle_returns_409(env):
    r = settle(env)
    assert r.status_code == 409 and r.json()["detail"] == "nothing_to_settle"
    assert env.count("settlements") == 0


@pytest.mark.parametrize("role", [Role.producer, Role.coproducer])
def test_only_the_coordinator_can_use_billing(env, role):
    env.login(role, "x")
    assert env.client.post("/api/billing/settlements", json={"period_id": env.period}).status_code == 403
    assert env.client.get("/api/billing/settlements", params={"period_id": env.period}).status_code == 403
    assert env.client.get("/api/billing/parties").status_code == 403
    assert env.client.post("/api/billing/payments",
                           json={"party_id": env.clara, "period_id": env.period, "amount": "1"}).status_code == 403


def test_billing_is_scoped_to_the_amap_of_the_manager(env):
    subscribe_as(env, env.clara, "Clara")
    env.login(Role.coordinator, "other", amap=OTHER_AMAP)
    assert env.client.post("/api/billing/settlements", json={"period_id": env.period}).status_code == 404
    assert env.client.get("/api/billing/settlements", params={"period_id": env.period}).json() == []
    assert env.client.get("/api/billing/parties").json() == []
    r = env.client.post("/api/billing/payments", json={"party_id": env.clara, "period_id": env.period, "amount": "1"})
    assert r.status_code == 404


@pytest.mark.parametrize("amount", ["0", "-5", "1.234", "abc"])
def test_payment_amount_must_be_positive_with_two_decimals(env, amount):
    env.login(Role.coordinator, "coord")
    r = env.client.post("/api/billing/payments", json={"party_id": env.clara, "period_id": env.period, "amount": amount})
    assert r.status_code == 422 and env.count("payments") == 0


def test_payment_party_must_exist_in_the_amap_and_not_be_a_coordinator(env):
    coordinator = env.add_user("coordinator", "Ana")
    env.login(Role.coordinator, coordinator)
    for party in (coordinator, "not-an-id", "000000000000000000000000"):
        r = env.client.post("/api/billing/payments", json={"party_id": party, "period_id": env.period, "amount": "1"})
        assert r.status_code == 404 and r.json()["detail"] == "party_not_found"


def test_parties_lists_co_producers_and_producers_of_the_amap(env):
    env.add_user("producer", "Other", OTHER_AMAP)
    env.login(Role.coordinator, "coord")
    parties = env.client.get("/api/billing/parties").json()
    assert [(p["role"], p["name"]) for p in parties] == [("coproducer", "Carlos"), ("coproducer", "Clara"), ("producer", "Paulo")]


def test_overview_lists_the_latest_version_of_each_settled_period(env):
    subscribe_as(env, env.clara, "Clara")
    settle(env)
    settle(env)
    env.login(Role.coordinator, "coord")
    rows = env.client.get("/api/billing").json()
    assert len(rows) == 1
    assert rows[0]["version"] == 2 and rows[0]["period_name"] == "Winter"
    assert rows[0]["summary"]["total_payable"] == "9.95"


def test_overview_is_empty_for_another_amap_and_closed_to_other_roles(env):
    subscribe_as(env, env.clara, "Clara")
    settle(env)
    env.login(Role.coordinator, "other", amap=OTHER_AMAP)
    assert env.client.get("/api/billing").json() == []
    env.login(Role.coproducer, env.clara, "Clara")
    assert env.client.get("/api/billing").status_code == 403
