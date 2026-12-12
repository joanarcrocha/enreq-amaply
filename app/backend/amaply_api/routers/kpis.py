"""US7: coordinator-only management measures, never writes or settles money."""
from decimal import DecimalException
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException
from ..db import get_db
from ..deps import require_roles
from ..kpi_calc import calculate_kpis
from ..schemas import Role, UserPublic
from .periods import find_period

router = APIRouter(prefix="/kpis", tags=["kpis (S1-US7)"])


@router.get("")
async def list_items(period_id: str, user: UserPublic = Depends(require_roles(Role.coordinator))):
    period = await find_period(period_id, user.amap_id)
    if not period:
        raise HTTPException(404, "period_not_found")
    query = {"amap_id": user.amap_id, "period_id": period_id}
    allocations = [a async for a in get_db().subscription_allocations.find({**query, "status": "active"})]
    deliveries = [d async for d in get_db().deliveries.find(query)]
    try:
        result = calculate_kpis(allocations, deliveries)
    except (KeyError, ValueError, TypeError, DecimalException):
        raise HTTPException(422, "invalid_kpi_data")
    ids = {row["producer_id"] for row in result["producers"]}
    lookup = list(ids)
    for identifier in ids:
        try:
            lookup.append(ObjectId(identifier))
        except (InvalidId, TypeError):
            pass
    names = {str(u["_id"]): u["name"] async for u in get_db().users.find({"_id": {"$in": lookup},
        "$or": [{"amap_id": user.amap_id}, {"memberships": {"$elemMatch": {"amap_id": user.amap_id}}}]})}
    for name in ("producers", "producer_deliveries"):
        for row in result[name]:
            row["producer_name"] = names.get(row["producer_id"], row["producer_id"])
    return {"period_id": period_id, "period_name": period["name"],
            "formula_version": "sprint1-v1", **result}
