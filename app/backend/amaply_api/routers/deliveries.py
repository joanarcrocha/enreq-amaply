"""US6: record deliveries from immutable US4 subscription allocations."""
from datetime import date, datetime, timezone
from decimal import Decimal
import asyncio
import logging

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Response
from pymongo.errors import DuplicateKeyError

from ..db import get_db
from ..delivery_models import Allocation, DeliveryIn
from ..deps import require_roles
from ..schemas import Role, UserPublic

router = APIRouter(prefix="/deliveries", tags=["deliveries (S1-US6)"])
producer = Depends(require_roles(Role.producer))


def scope(user):
    return {"producer_id": user.id, "amap_id": user.amap_id}


def allocation(doc):
    return Allocation(**{k: v for k, v in doc.items() if k != "_id"}, id=doc["_id"])


def public(record):
    if not record:
        return None
    return {k: v for k, v in record.items() if k not in {"_id", "request", "notification_id"}}


@router.get("")
async def list_items(delivery_date: date | None = None, period_id: str | None = None,
                     user: UserPublic = producer):
    query = {**scope(user), "status": "active"}
    if delivery_date:
        query["delivery_date"] = delivery_date.isoformat()
    if period_id:
        query["period_id"] = period_id
    items, totals = [], {}
    async for doc in get_db().subscription_allocations.find(query).sort("delivery_date", 1):
        source = allocation(doc)
        record = await get_db().deliveries.find_one({"_id": source.id, **scope(user)})
        items.append({"allocation": source.model_dump(mode="json"), "record": public(record)})
        key = (source.period_id, source.offer_id, source.delivery_date.isoformat(),
               source.collection_point, source.product_id, source.unit)
        total = totals.setdefault(key, {"period_id": key[0], "offer_id": key[1], "delivery_date": key[2],
            "collection_point": key[3], "product_id": key[4], "unit": key[5], "product_name": source.product_name,
            "expected_quantity": Decimal(0), "recorded_quantity": Decimal(0), "unrecorded_count": 0})
        total["expected_quantity"] += source.expected_quantity
        if record:
            total["recorded_quantity"] += Decimal(record["actual_quantity"])
        else:
            total["unrecorded_count"] += 1
    return {"items": items, "totals": [{**t, "expected_quantity": str(t["expected_quantity"]),
            "recorded_quantity": str(t["recorded_quantity"])} for t in totals.values()]}


async def send_notification(record):
    """Retryable outbox: one deterministic notification per immutable delivery."""
    try:
        await get_db().notifications.update_one({"_id": ObjectId(record["notification_id"])},
            {"$setOnInsert": {"user_id": record["coproducer_id"], "amap_id": record["amap_id"],
                "message_key": "delivery" + (record["resolution"]["kind"].title() if record["resolution"] else "Recorded"), "params": {"product": record["product_name"],
                "date": record["delivery_date"]}, "read": False, "created_at": record["recorded_at"]}}, upsert=True)
        await get_db().deliveries.update_one({"_id": record["_id"]}, {"$set": {"notification_pending": False}})
        record["notification_pending"] = False
    except Exception:
        logging.getLogger(__name__).warning("Delivery notification pending for retry", exc_info=True)
        # The delivery is saved; an identical PUT retries this outbox safely.
        record["notification_pending"] = True


async def retry_notifications():
    """Drain the persisted outbox every 30 seconds; restart-safe and idempotent."""
    while True:
        try:
            async for record in get_db().deliveries.find({"notification_pending": True}).limit(100):
                await send_notification(record)
        except Exception:
            logging.getLogger(__name__).warning("Delivery outbox unavailable; will retry")
        await asyncio.sleep(30)


@router.put("/{allocation_id}")
async def record_delivery(allocation_id: str, body: DeliveryIn, response: Response,
                          user: UserPublic = producer):
    request = body.model_dump(mode="json")
    existing = await get_db().deliveries.find_one({"_id": allocation_id, **scope(user)})
    if existing:
        if existing["request"] != request:
            raise HTTPException(409, "delivery_already_recorded")
        await send_notification(existing)
        return public(existing)
    doc = await get_db().subscription_allocations.find_one({"_id": allocation_id, **scope(user), "status": "active"})
    if not doc:
        raise HTTPException(404, "allocation_not_found")
    source = allocation(doc)
    shortage = body.actual_quantity < source.expected_quantity
    if shortage != (body.resolution is not None):
        raise HTTPException(422, "resolution_required_for_shortage_only")
    if body.resolution and body.resolution.kind == "replacement":
        replacement = await get_db().products.find_one({"_id": body.resolution.replacement_product_id, **scope(user)})
        if not replacement:
            raise HTTPException(422, "invalid_replacement")
    record = {"_id": allocation_id, "allocation_id": allocation_id, **source.model_dump(mode="json", exclude={"id", "status"}),
        **request, "delta_quantity": str(body.actual_quantity - source.expected_quantity),
        "resolution_status": "pending" if shortage else None,
        "recorded_at": datetime.now(timezone.utc).isoformat(), "recorded_by": user.id,
        "request": request, "notification_pending": True, "notification_id": str(ObjectId())}
    try:
        await get_db().deliveries.insert_one(record)
        response.status_code = 201
    except DuplicateKeyError:
        existing = await get_db().deliveries.find_one({"_id": allocation_id, **scope(user)})
        if not existing or existing["request"] != request:
            raise HTTPException(409, "delivery_already_recorded")
        record = existing
    await send_notification(record)
    return public(record)
