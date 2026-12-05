from datetime import datetime, timezone

from ..db import get_db


async def notify(user_ids: list[str], message_key: str, **params) -> None:
    """Create an in-app notification for each user (used by S1-US2 and others).

    message_key is a translation key understood by the frontend, so the same
    notification renders in English or Portuguese.
    """
    if not user_ids:
        return
    now = datetime.now(timezone.utc).isoformat()
    await get_db().notifications.insert_many(
        [
            {"user_id": uid, "message_key": message_key, "params": params, "read": False, "created_at": now}
            for uid in user_ids
        ]
    )
