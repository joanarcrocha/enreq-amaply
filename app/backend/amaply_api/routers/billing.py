"""S1-US5: owner Rodrigo. Main role: coordinator (AMAP manager).

The manager triggers the calculation of what each co-producer must pay and what each producer
must receive for a period, from the subscriptions (US4), the recorded deliveries (US6), the
payments recorded and the balance carried over from the previous period. The calculation
itself is in settlement_calc.py. Every calculation is a new, immutable version (NFR-S-05).

  GET  /billing                      latest settlement of every settled period
  POST /billing/settlements          calculate a new version for a period
  GET  /billing/settlements?period_id= versions of a period, newest first
  GET  /billing/parties              co-producers and producers of the AMAP
  POST /billing/payments             record a payment received from a co-producer, or paid
                                     out to a producer (append-only)
  GET  /billing/payments?period_id=  payments of a period
"""
from datetime import date, datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError

from ..billing_models import PaymentIn, SettlementIn
from ..db import get_db
from ..deps import members_filter, require_roles, roles_in
from ..schemas import Role, UserPublic
from ..settlement_calc import compute_settlement
from .periods import find_period

router = APIRouter(prefix="/billing", tags=["billing (S1-US5)"])
manager = Depends(require_roles(Role.coordinator))


def public(doc: dict) -> dict:
    return {**{k: v for k, v in doc.items() if k != "_id"}, "id": str(doc["_id"])}


async def previous_closing(amap_id: str, period: dict) -> tuple[dict | None, str | None]:
    """Closing balances of the latest version of the closest earlier period that was settled."""
    db = get_db()
    async for earlier in db.periods.find(
            {"amap_id": amap_id, "start_date": {"$lt": period["start_date"]}}).sort("start_date", -1):
        async for last in db.settlements.find(
                {"amap_id": amap_id, "period_id": str(earlier["_id"])}).sort("version", -1).limit(1):
            return ({"coproducers": {c["party_id"]: c["balance"] for c in last["coproducers"]},
                     "producers": {p["party_id"]: p["balance"] for p in last["producers"]}}, last["_id"])
    return None, None


@router.get("")
async def overview(user: UserPublic = manager):
    """Latest version of the settlement of every period already settled, newest calculation first."""
    latest: dict[str, dict] = {}
    async for doc in get_db().settlements.find({"amap_id": user.amap_id}).sort("version", 1):
        latest[doc["period_id"]] = doc
    rows = [{"id": d["_id"], "period_id": d["period_id"], "period_name": d["period_name"], "version": d["version"],
             "as_of": d["as_of"], "calculated_at": d["calculated_at"], "summary": d["summary"]}
            for d in latest.values()]
    return sorted(rows, key=lambda r: r["calculated_at"], reverse=True)


@router.post("/settlements", status_code=status.HTTP_201_CREATED)
async def calculate(body: SettlementIn, user: UserPublic = manager):
    db = get_db()
    period = await find_period(body.period_id, user.amap_id)
    if not period:
        raise HTTPException(404, "period_not_found")
    scope = {"amap_id": user.amap_id, "period_id": body.period_id}
    allocations = [a async for a in db.subscription_allocations.find({**scope, "status": "active"})]
    payments = [p async for p in db.payments.find(scope)]
    if not allocations and not payments:
        raise HTTPException(409, "nothing_to_settle")
    deliveries = {d["_id"]: d async for d in db.deliveries.find(scope)}
    names = {str(u["_id"]): u["name"] async for u in db.users.find(members_filter(user.amap_id))}
    previous, previous_id = await previous_closing(user.amap_id, period)
    as_of = body.as_of or datetime.now(timezone.utc).date()

    result = compute_settlement(allocations, deliveries, payments, previous, names, as_of)

    version = 1
    async for last in db.settlements.find(scope).sort("version", -1).limit(1):
        version = last["version"] + 1
    doc = {"_id": f"{body.period_id}:{version}", "amap_id": user.amap_id, "period_id": body.period_id,
           "period_name": period["name"], "version": version, "as_of": as_of.isoformat(),
           "calculated_at": datetime.now(timezone.utc).isoformat(), "calculated_by": user.id,
           "previous_settlement_id": previous_id, **result}
    try:
        await db.settlements.insert_one(doc)
    except DuplicateKeyError:  # two managers calculating at the same moment
        raise HTTPException(409, "concurrent_settlement")
    return public(doc)


@router.get("/settlements")
async def list_settlements(period_id: str, user: UserPublic = manager):
    cursor = get_db().settlements.find({"amap_id": user.amap_id, "period_id": period_id}).sort("version", -1)
    return [public(d) async for d in cursor]


def party_role(doc: dict, amap_id: str) -> str:
    """Role under which a user takes part in settlements of one AMAP.

    A person who is both co-producer and producer there is listed once, as
    co-producer (the first match), because a payment has a single party_role.
    """
    held = roles_in(doc, amap_id)
    return next(r for r in ("coproducer", "producer") if r in held)


@router.get("/parties")
async def parties(user: UserPublic = manager):
    cursor = get_db().users.find({"$or": [members_filter(user.amap_id, "coproducer"), members_filter(user.amap_id, "producer")]})
    found = [{"id": str(u["_id"]), "name": u["name"], "role": party_role(u, user.amap_id)} async for u in cursor]
    return sorted(found, key=lambda u: (u["role"], u["name"]))


@router.post("/payments", status_code=status.HTTP_201_CREATED)
async def record_payment(body: PaymentIn, user: UserPublic = manager):
    db = get_db()
    if not await find_period(body.period_id, user.amap_id):
        raise HTTPException(404, "period_not_found")
    try:
        party_oid = ObjectId(body.party_id)
    except (InvalidId, TypeError):
        raise HTTPException(404, "party_not_found")
    party = await db.users.find_one({"_id": party_oid, "$or": [members_filter(user.amap_id, "coproducer"),
                                                                members_filter(user.amap_id, "producer")]})
    if not party:
        raise HTTPException(404, "party_not_found")
    doc = {"amap_id": user.amap_id, "period_id": body.period_id, "party_id": body.party_id,
           "party_role": party_role(party, user.amap_id), "party_name": party["name"], "amount": str(body.amount),
           "note": body.note, "recorded_by": user.id, "recorded_at": datetime.now(timezone.utc).isoformat()}
    doc["_id"] = (await db.payments.insert_one(doc)).inserted_id
    return public(doc)


@router.get("/payments")
async def list_payments(period_id: str, user: UserPublic = manager):
    cursor = get_db().payments.find({"amap_id": user.amap_id, "period_id": period_id}).sort("recorded_at", -1)
    return [public(d) async for d in cursor]
