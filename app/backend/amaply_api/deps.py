from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .db import get_db
from .schemas import Role, UserPublic
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def to_public(doc: dict) -> UserPublic:
    return UserPublic(
        id=str(doc["_id"]),
        name=doc["name"],
        email=doc["email"],
        role=doc["role"],
        amap_id=doc["amap_id"],
    )


async def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> UserPublic:
    user_id = decode_token(creds.credentials) if creds else None
    if not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    doc = await get_db().users.find_one({"_id": ObjectId(user_id)})
    if not doc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return to_public(doc)


def require_roles(*roles: Role):
    """Dependency factory: Depends(require_roles(Role.producer)) limits an endpoint to a role."""

    async def check(user: UserPublic = Depends(current_user)) -> UserPublic:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Role not allowed")
        return user

    return check
