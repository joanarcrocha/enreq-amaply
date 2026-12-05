from bson import ObjectId
from fastapi import APIRouter, Depends

from ..db import get_db
from ..deps import current_user
from ..schemas import NotificationOut, UserPublic

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
async def list_notifications(user: UserPublic = Depends(current_user)):
    cursor = get_db().notifications.find({"user_id": user.id}).sort("created_at", -1).limit(30)
    return [
        NotificationOut(
            id=str(d["_id"]), message_key=d["message_key"], params=d["params"],
            read=d["read"], created_at=d["created_at"],
        )
        async for d in cursor
    ]


@router.post("/{notification_id}/read", status_code=204)
async def mark_read(notification_id: str, user: UserPublic = Depends(current_user)):
    await get_db().notifications.update_one(
        {"_id": ObjectId(notification_id), "user_id": user.id}, {"$set": {"read": True}}
    )
