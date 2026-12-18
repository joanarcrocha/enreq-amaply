"""S1-US3: creating offers, and the offer contract consumed by US4."""
import pytest

from amaply_api.routers import offers
from amaply_api.schemas import Role
from support_rodrigo import OTHER_AMAP, TODAY, AMAP, Env

PRICE = {"amount": "2.50", "currency": "EUR"}


def product(env, pid, owner, amap=AMAP, **over):
    doc = {"_id": pid, "producer_id": owner, "amap_id": amap, "kind": "simple", "name": pid.title(),
           "description": f"{pid} description", "image_path": f"/api/catalogue-images/{'a' * 64}.webp",
           "delivery_unit": "kg", "reference_price": PRICE, "components": [], "version": 1, **over}
    env.run(env.db.products.insert_one(doc))
    return doc


@pytest.fixture
def env(monkeypatch):
    e = Env(monkeypatch)
    monkeypatch.setattr(offers, "get_db", lambda: e.db)
    monkeypatch.setattr(offers, "today", lambda: TODAY)
    e.app.include_router(offers.router, prefix="/api")
    e.producer = e.add_user("producer", "Paulo")
    e.clara = e.add_user("coproducer", "Clara")
    e.period = e.add_period()  # delivery dates 2027-01-15 and 2027-01-29
    product(e, "carrots", e.producer)
    product(e, "eggs", e.producer, delivery_unit="unit", reference_price={"amount": "0.40", "currency": "EUR"})
    product(e, "basket", e.producer, kind="composite", delivery_unit="basket",
            reference_price={"amount": "15.00", "currency": "EUR"},
            components=[{"product_id": "carrots", "quantity": "1.5", "unit": "kg"}])
    e.login(Role.producer, e.producer, "Paulo")
    return e


def body(env, **over):
    b = {
        "period_id": env.period, "collection_point": "Porto, Rua das Flores",
        "items": [
            {"product_id": "carrots", "product_version": 1, "delivery_dates": ["2027-01-29", "2027-01-15"]},
            {"product_id": "eggs", "product_version": 1, "unit_price": {"amount": "0.35", "currency": "EUR"},
             "delivery_dates": ["2027-01-15"]},
        ],
        "payment_methods": ["mbway", "transfer"], "installment_options": [3, 1],
    }
    b.update(over)
    return b


def create(env, **over):
    return env.client.post("/api/offers", json=body(env, **over))


def test_offer_follows_the_contract_read_by_us4(env):
    r = create(env)
    assert r.status_code == 201
    o = r.json()
    assert isinstance(o["id"], str)
    assert (o["amap_id"], o["producer_id"], o["period_id"], o["status"]) == (AMAP, env.producer, env.period, "published")
    assert o["collection_point"] == "Porto, Rua das Flores"
    carrots, eggs = o["items"]
    assert carrots["unit_price"] == PRICE  # defaults to the catalogue reference price
    assert carrots["delivery_dates"] == ["2027-01-15", "2027-01-29"]
    assert (carrots["product_name"], carrots["unit"]) == ("Carrots", "kg")
    assert eggs["unit_price"] == {"amount": "0.35", "currency": "EUR"}  # agreed price chosen by the producer
    assert o["payment_methods"] == ["mbway", "transfer"]
    assert o["installment_options"] == [1, 3]


def test_a_co_producer_can_subscribe_to_a_created_offer(env):
    """End to end with Rodrigo's US4: the offer saved by US3 is accepted as is."""
    offer_id = create(env).json()["id"]
    env.login(Role.coproducer, env.clara, "Clara")
    available = env.client.get("/api/subscriptions/available-offers").json()
    assert [a["offer"]["id"] for a in available] == [offer_id]
    r = env.client.post("/api/subscriptions", json={
        "offer_id": offer_id,
        "lines": [{"product_id": "carrots", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "2"}]},
                  {"product_id": "eggs", "deliveries": [{"delivery_date": "2027-01-15", "quantity": "6"}]}],
        "payment": {"method": "mbway", "installments": 3},
    })
    assert r.status_code == 201, r.json()
    assert r.json()["total_amount"] == "7.10"  # 2*2.50 + 6*0.35


def test_snapshot_keeps_offer_terms_when_the_catalogue_changes(env):
    offer_id = create(env).json()["id"]
    env.run(env.db.products.update_one({"_id": "carrots"}, {"$set": {"name": "Purple carrots", "version": 2,
                                                                     "reference_price": {"amount": "9.00", "currency": "EUR"}}}))
    item = env.client.get(f"/api/offers/{offer_id}").json()["items"][0]
    assert (item["product_name"], item["unit_price"]["amount"], item["product_version"]) == ("Carrots", "2.50", 1)


def test_composite_is_a_seasonal_basket_with_its_components(env):
    r = create(env, items=[{"product_id": "basket", "product_version": 1, "delivery_dates": ["2027-01-15"]}])
    item = r.json()["items"][0]
    assert item["offer_type"] == "seasonal_basket"
    assert item["components"][0]["product_name"] == "Carrots"
    assert create(env).json()["items"][0]["offer_type"] == "individual_product"


def test_draft_is_hidden_from_co_producers_until_published(env):
    offer_id = create(env, publish=False).json()["id"]
    env.login(Role.coproducer, env.clara, "Clara")
    assert env.client.get("/api/subscriptions/available-offers").json() == []
    env.login(Role.producer, env.producer, "Paulo")
    assert env.client.post(f"/api/offers/{offer_id}/publish").json()["status"] == "published"
    assert env.client.post(f"/api/offers/{offer_id}/publish").status_code == 409
    env.login(Role.coproducer, env.clara, "Clara")
    assert len(env.client.get("/api/subscriptions/available-offers").json()) == 1


@pytest.mark.parametrize("over, code, detail", [
    ({"period_id": "000000000000000000000000"}, 404, "period_not_found"),
    ({"items": [{"product_id": "ghost", "product_version": 1, "delivery_dates": ["2027-01-15"]}]}, 422, "product_not_in_catalogue"),
    ({"items": [{"product_id": "carrots", "product_version": 2, "delivery_dates": ["2027-01-15"]}]}, 409, "stale_product"),
    ({"items": [{"product_id": "carrots", "product_version": 1, "delivery_dates": ["2027-02-01"]}]}, 422, "date_not_in_period"),
    ({"items": [{"product_id": "carrots", "product_version": 1, "delivery_dates": ["2027-01-15", "2027-01-15"]}]}, 422, "duplicate_date"),
    ({"items": [{"product_id": "carrots", "product_version": 1, "delivery_dates": ["2027-01-15"]}] * 2}, 422, "duplicate_product"),
])
def test_invalid_offers_are_refused(env, over, code, detail):
    r = create(env, **over)
    assert (r.status_code, r.json()["detail"]) == (code, detail)


@pytest.mark.parametrize("over", [
    {"payment_methods": ["cash"]}, {"payment_methods": []}, {"installment_options": [0]},
    {"installment_options": [13]}, {"installment_options": [2, 2]}, {"collection_point": "  "}, {"items": []},
    {"items": [{"product_id": "carrots", "product_version": 1, "delivery_dates": ["2027-01-15"],
                "unit_price": {"amount": "-1", "currency": "EUR"}}]},
])
def test_field_validation(env, over):
    assert create(env, **over).status_code == 422


def test_period_already_ended_is_refused(env, monkeypatch):
    monkeypatch.setattr(offers, "today", lambda: TODAY.replace(month=4))
    assert create(env).json()["detail"] == "period_closed"


def test_products_of_another_producer_or_amap_cannot_be_offered(env):
    other = env.add_user("producer", "Rui")
    product(env, "rui-apples", other)
    product(env, "far-pears", env.producer, amap=OTHER_AMAP)
    for pid in ("rui-apples", "far-pears"):
        r = create(env, items=[{"product_id": pid, "product_version": 1, "delivery_dates": ["2027-01-15"]}])
        assert r.json()["detail"] == "product_not_in_catalogue"


def test_period_of_another_amap_is_not_found(env):
    foreign = env.add_period(amap=OTHER_AMAP)
    assert create(env, period_id=foreign).json()["detail"] == "period_not_found"


def test_visibility_producer_sees_own_coordinator_sees_all(env):
    mine = create(env).json()["id"]
    rui = env.add_user("producer", "Rui")
    product(env, "apples", rui)
    env.login(Role.producer, rui, "Rui")
    theirs = create(env, items=[{"product_id": "apples", "product_version": 1, "delivery_dates": ["2027-01-15"]}]).json()["id"]
    assert [o["id"] for o in env.client.get("/api/offers").json()] == [theirs]
    assert env.client.get(f"/api/offers/{mine}").status_code == 404
    env.login(Role.coordinator, env.add_user("coordinator", "Ana"), "Ana")
    assert {o["id"] for o in env.client.get("/api/offers").json()} == {mine, theirs}
    assert env.client.post("/api/offers", json=body(env)).status_code == 403
    env.login(Role.coproducer, env.clara, "Clara")
    assert env.client.get("/api/offers").status_code == 403


def test_basket_range_snapshot_survives_later_catalogue_changes(env):
    component = {"product_id": "carrots", "quantity": None,
                 "quantity_min": "0.75", "quantity_max": "1.25", "unit": "kg"}
    env.run(env.db.products.update_one({"_id": "basket"}, {"$set": {"components": [component]}}))
    saved = create(env, items=[{"product_id": "basket", "product_version": 1,
                              "delivery_dates": ["2027-01-15"]}]).json()
    assert saved["items"][0]["components"][0]["quantity_min"] == "0.75"
    env.run(env.db.products.update_one({"_id": "basket"}, {"$set": {
        "components": [{**component, "quantity_min": "2", "quantity_max": "3"}], "version": 2}}))
    historical = env.client.get('/api/offers/' + saved["id"]).json()
    assert historical["items"][0]["components"][0]["quantity_max"] == "1.25"
