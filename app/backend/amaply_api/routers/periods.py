"""S1-US2: owner Rodrigo. Main role: coordinator.

The AMAP manager (coordinator) defines a subscription period: a start date, an end
date and the dates on which baskets are delivered. When the period is created, every
producer of the same AMAP is notified automatically (in-app notification).

Endpoints (all under /api, every query is filtered by the caller's AMAP):
  POST /periods        coordinator            create a period and notify producers
  GET  /periods        any role of the AMAP   list the AMAP's periods, newest first
  GET  /periods/{id}   any role of the AMAP   one period

Dates are stored as ISO strings (yyyy-mm-dd), which sort correctly and avoid the
datetime-vs-date conversion MongoDB would otherwise force on us.
"""

from datetime import date, datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..db import get_db
from ..deps import current_user, members_filter, require_roles
from ..schemas import Role, UserPublic
from ..services.notifications import notify

router = APIRouter(prefix="/periods", tags=["periods (S1-US2)"])


class PeriodIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    start_date: date
    end_date: date
    delivery_dates: list[date]

    @model_validator(mode="after")
    def check_dates(self) -> "PeriodIn":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        if not self.delivery_dates:
            raise ValueError("at least one delivery date is required")
        if len(set(self.delivery_dates)) != len(self.delivery_dates):
            raise ValueError("delivery dates must be unique")
        if any(d < self.start_date or d > self.end_date for d in self.delivery_dates):
            raise ValueError("delivery dates must fall inside the period")
        return self


class PeriodOut(BaseModel):
    id: str
    name: str
    start_date: str
    end_date: str
    delivery_dates: list[str]
    created_at: str
    notified_producers: int


def to_out(doc: dict) -> PeriodOut:
    return PeriodOut(
        id=str(doc["_id"]),
        name=doc["name"],
        start_date=doc["start_date"],
        end_date=doc["end_date"],
        delivery_dates=doc["delivery_dates"],
        created_at=doc["created_at"],
        notified_producers=doc.get("notified_producers", 0),
    )


@router.post("", response_model=PeriodOut, status_code=status.HTTP_201_CREATED)
async def create_period(body: PeriodIn, user: UserPublic = Depends(require_roles(Role.coordinator))):
    db = get_db()
    doc = {
        "amap_id": user.amap_id,
        "name": body.name,
        "start_date": body.start_date.isoformat(),
        "end_date": body.end_date.isoformat(),
        "delivery_dates": sorted(d.isoformat() for d in body.delivery_dates),
        "created_by": user.id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "notified_producers": 0,
    }
    doc["_id"] = (await db.periods.insert_one(doc)).inserted_id

    producer_ids = [
        str(p["_id"])
        async for p in db.users.find(members_filter(user.amap_id, Role.producer), {"_id": 1})
    ]
    await notify(producer_ids, "period_opened", name=body.name)
    # Recorded after the notifications went out, so a failure in notify() leaves 0 here.
    await db.periods.update_one({"_id": doc["_id"]}, {"$set": {"notified_producers": len(producer_ids)}})
    doc["notified_producers"] = len(producer_ids)
    return to_out(doc)


@router.get("", response_model=list[PeriodOut])
async def list_periods(user: UserPublic = Depends(current_user)):
    cursor = get_db().periods.find({"amap_id": user.amap_id}).sort("start_date", -1)
    return [to_out(d) async for d in cursor]


async def find_period(period_id: str, amap_id: str) -> dict | None:
    """Shared by US4 and US5: a period of this AMAP, or None (also for malformed ids)."""
    try:
        oid = ObjectId(period_id)
    except (InvalidId, TypeError):
        return None
    return await get_db().periods.find_one({"_id": oid, "amap_id": amap_id})


@router.get("/{period_id}", response_model=PeriodOut)
async def get_period(period_id: str, user: UserPublic = Depends(current_user)):
    doc = await find_period(period_id, user.amap_id)
    if not doc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Period not found")
    return to_out(doc)
