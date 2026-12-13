"""S1-US4: owner Rodrigo. Main role: co-producer.

A co-producer subscribes to a producer's offer: products, quantities per delivery date, and
the payment method and number of instalments. Saving a subscription publishes one immutable
commitment per product and delivery date in `subscription_allocations`, the contract that
US6 (deliveries) and US5 (settlement) read. The agreed unit price is copied from the offer at
subscription time, so later catalogue or offer changes never alter an existing commitment.

  GET  /subscriptions/available-offers  co-producer   offers of the AMAP and whether open
  POST /subscriptions                   co-producer   subscribe (one per offer and co-producer)
  GET  /subscriptions                   co-producer: own; coordinator: all of the AMAP

Offer fields read here (US3, Joana): _id, amap_id, producer_id, period_id, collection_point,
items[{product_id, product_name, unit, unit_price{amount,currency}, delivery_dates[]}],
payment_methods[], installment_options[] and optional status ("published" by default).
"""
from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError
from pymongo.errors import DuplicateKeyError

from ..db import get_db
from ..delivery_models import Allocation
from ..deps import require_roles
from ..schemas import Role, UserPublic
from ..money import fmt, line_amount
from ..subscription_models import SubscriptionIn
from .periods import find_period

router = APIRouter(prefix="/subscriptions", tags=["subscriptions (S1-US4)"])
coproducer = Depends(require_roles(Role.coproducer))


def today() -> date:
    return datetime.now(timezone.utc).date()


def public(doc: dict) -> dict:
    return {**{k: v for k, v in doc.items() if k != "_id"}, "id": doc["_id"]}


def period_state(period: dict) -> str:
    now = today().isoformat()
    if now < period["start_date"]:
        return "not_open"
    if now > period["end_date"]:
        return "closed"
    return "open"


@router.get("/available-offers")
async def available_offers(user: UserPublic = coproducer):
    db = get_db()
    result = []
    async for offer in db.offers.find({"amap_id": user.amap_id}).sort("_id", 1):
        if offer.get("status", "published") != "published":
            continue
        period = await find_period(offer["period_id"], user.amap_id)
        if not period:
            continue
        mine = await db.subscriptions.find_one({"_id": f"{offer['_id']}:{user.id}"})
        result.append({
            "offer": public(offer),
            "period": {"id": str(period["_id"]), "name": period["name"], "start_date": period["start_date"],
                       "end_date": period["end_date"], "open": period_state(period) == "open"},
            "subscription_id": mine["_id"] if mine else None,
        })
    return result


@router.post("", status_code=status.HTTP_201_CREATED)
async def subscribe(body: SubscriptionIn, user: UserPublic = coproducer):
    db = get_db()
    offer = await db.offers.find_one({"_id": body.offer_id, "amap_id": user.amap_id})
    if not offer or offer.get("status", "published") != "published":
        raise HTTPException(404, "offer_not_found")
    period = await find_period(offer["period_id"], user.amap_id)
    if not period:
        raise HTTPException(404, "period_not_found")
    state = period_state(period)
    if state != "open":
        raise HTTPException(409, f"period_{state}")

    items = {i["product_id"]: i for i in offer["items"]}
    if body.payment.method not in offer.get("payment_methods", []):
        raise HTTPException(422, "payment_method_not_offered")
    if body.payment.installments not in offer.get("installment_options", [1]):
        raise HTTPException(422, "installments_not_offered")
    if len({line.product_id for line in body.lines}) != len(body.lines):
        raise HTTPException(422, "duplicate_product")

    sid = f"{offer['_id']}:{user.id}"  # deterministic: one subscription per offer and co-producer
    now = datetime.now(timezone.utc).isoformat()
    lines, allocations, total = [], [], Decimal(0)
    for line in body.lines:
        item = items.get(line.product_id)
        if not item:
            raise HTTPException(422, "product_not_in_offer")
        dates = [d.delivery_date.isoformat() for d in line.deliveries]
        if len(set(dates)) != len(dates):
            raise HTTPException(422, "duplicate_date")
        if any(d not in item["delivery_dates"] for d in dates):
            raise HTTPException(422, "date_not_offered")
        deliveries = []
        for choice in line.deliveries:
            amount = line_amount(choice.quantity, item["unit_price"]["amount"])
            total += amount
            deliveries.append({"delivery_date": choice.delivery_date.isoformat(),
                               "quantity": str(choice.quantity), "amount": fmt(amount)})
            try:
                source = Allocation(
                    id=f"{sid}:{line.product_id}:{choice.delivery_date.isoformat()}", amap_id=user.amap_id,
                    producer_id=offer["producer_id"], coproducer_id=user.id, coproducer_name=user.name,
                    subscription_id=sid, offer_id=offer["_id"], period_id=offer["period_id"],
                    product_id=line.product_id, product_name=item["product_name"],
                    delivery_date=choice.delivery_date, collection_point=offer["collection_point"],
                    unit=item["unit"], expected_quantity=choice.quantity,
                    agreed_unit_price=item["unit_price"], status="active")
            except ValidationError:
                raise HTTPException(422, "offer_data_invalid")
            doc = source.model_dump(mode="json")
            doc["_id"] = doc.pop("id")
            allocations.append(doc)
        lines.append({"product_id": line.product_id, "product_name": item["product_name"], "unit": item["unit"],
                      "unit_price": item["unit_price"], "deliveries": deliveries})

    subscription = {
        "_id": sid, "amap_id": user.amap_id, "coproducer_id": user.id, "coproducer_name": user.name,
        "offer_id": offer["_id"], "period_id": offer["period_id"], "producer_id": offer["producer_id"],
        "collection_point": offer["collection_point"],
        "payment": {"method": body.payment.method, "installments": body.payment.installments},
        "lines": lines, "total_amount": fmt(total), "status": "active", "created_at": now,
    }
    try:
        await db.subscriptions.insert_one(subscription)
    except DuplicateKeyError:
        raise HTTPException(409, "already_subscribed")
    try:
        await db.subscription_allocations.insert_many(allocations)
    except Exception:
        # No multi-document transaction on the shared free tier: undo by hand so the
        # subscription never exists without its commitments.
        await db.subscription_allocations.delete_many({"subscription_id": sid})
        await db.subscriptions.delete_one({"_id": sid})
        raise
    return public(subscription)


@router.get("")
async def list_subscriptions(period_id: str | None = None,
                             user: UserPublic = Depends(require_roles(Role.coproducer, Role.coordinator))):
    query: dict = {"amap_id": user.amap_id}
    if user.role == Role.coproducer:
        query["coproducer_id"] = user.id
    if period_id:
        query["period_id"] = period_id
    return [public(d) async for d in get_db().subscriptions.find(query).sort("created_at", -1)]
