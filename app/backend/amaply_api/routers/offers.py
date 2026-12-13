"""S1-US3: owner Joana. Main role: producer.

A producer creates the offer for a subscription period defined by the AMAP manager (US2):
the delivery dates, the products from their own catalogue (US1), the payment methods and
the instalment options. US4 reads published offers from the `offers` collection.

  POST /offers                producer               create (published, or draft with publish=false)
  POST /offers/{id}/publish   producer (owner)       publish a draft
  GET  /offers                producer: own; coordinator: all of the AMAP
  GET  /offers/{id}           producer (owner), coordinator

Document read by US4 (contract in docs/sprint1/us2-us4-us5-contract.en.md, section
"What US4 reads from the offer"): _id (text), amap_id, producer_id, period_id, status,
collection_point, items[{product_id, product_name, unit, unit_price{amount,currency},
delivery_dates[]}], payment_methods[], installment_options[]. Each item also keeps a
snapshot of the catalogue product (US1 contract, "What Joana should implement in US3"),
so later catalogue edits never change an offer. A published offer cannot be edited.
"""
from datetime import date, datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from ..db import get_db
from ..deps import require_roles
from ..offer_models import OfferIn
from ..schemas import Role, UserPublic
from .periods import find_period

router = APIRouter(prefix="/offers", tags=["offers (S1-US3)"])
producer = Depends(require_roles(Role.producer))
reader = Depends(require_roles(Role.producer, Role.coordinator))


def today() -> date:
    return datetime.now(timezone.utc).date()


def public(doc: dict) -> dict:
    return {**{k: v for k, v in doc.items() if k != "_id"}, "id": doc["_id"]}


def offer_type(product: dict) -> str:
    """SRS FR-20: seasonal basket (content decided by the producer) or individual product.
    Assumption: a composite catalogue product or one sold by the basket is a seasonal basket."""
    return "seasonal_basket" if product["kind"] == "composite" or product["delivery_unit"] == "basket" \
        else "individual_product"


async def build_item(item, period_dates: set[str], user: UserPublic) -> dict:
    db = get_db()
    product = await db.products.find_one({"_id": item.product_id, "producer_id": user.id, "amap_id": user.amap_id})
    if not product:
        raise HTTPException(422, "product_not_in_catalogue")
    if product["version"] != item.product_version:
        raise HTTPException(409, "stale_product")
    dates = [d.isoformat() for d in item.delivery_dates]
    if len(set(dates)) != len(dates):
        raise HTTPException(422, "duplicate_date")
    if any(d not in period_dates for d in dates):
        raise HTTPException(422, "date_not_in_period")
    components = []
    for c in product.get("components", []):
        child = await db.products.find_one({"_id": c["product_id"], "producer_id": user.id, "amap_id": user.amap_id})
        components.append({**c, "product_name": child["name"] if child else None,
                           "product_version": child["version"] if child else None})
    price = item.unit_price.model_dump(mode="json") if item.unit_price else product["reference_price"]
    return {
        "product_id": product["_id"],
        "product_name": product["name"],
        "unit": product["delivery_unit"],
        "unit_price": price,
        "delivery_dates": sorted(dates),
        "offer_type": offer_type(product),
        # Snapshot of the catalogue product at offer time (US1 contract).
        "product_version": product["version"],
        "description": product["description"],
        "image_path": product["image_path"],
        "kind": product["kind"],
        "components": components,
        "reference_price": product["reference_price"],
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_offer(body: OfferIn, user: UserPublic = producer):
    period = await find_period(body.period_id, user.amap_id)
    if not period:
        raise HTTPException(404, "period_not_found")
    if today().isoformat() > period["end_date"]:
        raise HTTPException(409, "period_closed")
    if len({i.product_id for i in body.items}) != len(body.items):
        raise HTTPException(422, "duplicate_product")
    period_dates = set(period["delivery_dates"])
    items = [await build_item(i, period_dates, user) for i in body.items]
    now = datetime.now(timezone.utc).isoformat()
    doc = {
        "_id": str(uuid4()),  # text id: US4 builds "<offer_id>:<coproducer_id>" from it
        "amap_id": user.amap_id,
        "producer_id": user.id,
        "producer_name": user.name,
        "period_id": body.period_id,
        "period_name": period["name"],
        "status": "published" if body.publish else "draft",
        "collection_point": body.collection_point,
        "items": items,
        "payment_methods": body.payment_methods,
        "installment_options": body.installment_options,
        "created_at": now,
        "published_at": now if body.publish else None,
    }
    await get_db().offers.insert_one(doc)
    return public(doc)


@router.post("/{offer_id}/publish")
async def publish_offer(offer_id: str, user: UserPublic = producer):
    db = get_db()
    offer = await db.offers.find_one({"_id": offer_id, "amap_id": user.amap_id, "producer_id": user.id})
    if not offer:
        raise HTTPException(404, "offer_not_found")
    if offer["status"] == "published":
        raise HTTPException(409, "already_published")
    period = await find_period(offer["period_id"], user.amap_id)
    if not period:
        raise HTTPException(404, "period_not_found")
    if today().isoformat() > period["end_date"]:
        raise HTTPException(409, "period_closed")
    now = datetime.now(timezone.utc).isoformat()
    await db.offers.update_one({"_id": offer_id, "status": "draft"},
                               {"$set": {"status": "published", "published_at": now}})
    return public({**offer, "status": "published", "published_at": now})


def scope(user: UserPublic) -> dict:
    query = {"amap_id": user.amap_id}
    if user.role == Role.producer:
        query["producer_id"] = user.id
    return query


@router.get("")
async def list_offers(period_id: str | None = None, user: UserPublic = reader):
    query = scope(user)
    if period_id:
        query["period_id"] = period_id
    return [public(d) async for d in get_db().offers.find(query).sort("created_at", -1)]


@router.get("/{offer_id}")
async def get_offer(offer_id: str, user: UserPublic = reader):
    doc = await get_db().offers.find_one({"_id": offer_id, **scope(user)})
    if not doc:
        raise HTTPException(404, "offer_not_found")
    return public(doc)
