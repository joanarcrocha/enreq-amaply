"""S1-US1: owner Bendik. Main role: producer.

Skeleton only. Replace the stub below with the real endpoints of the story.
Every query must filter by user.amap_id (multi-AMAP) and every endpoint must
declare the roles allowed to call it with require_roles(...).
"""

from fastapi import APIRouter, Depends

from ..deps import require_roles
from ..schemas import Role, UserPublic

router = APIRouter(prefix="/catalogue", tags=["catalogue (S1-US1)"])


@router.get("")
async def list_items(user: UserPublic = Depends(require_roles(Role.producer, Role.coordinator))):
    return {"story": "S1-US1", "status": "not implemented", "items": []}
