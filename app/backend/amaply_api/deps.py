from bson import ObjectId
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .db import get_db
from .schemas import Membership, Role, UserPublic
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def memberships_of(doc: dict) -> list[dict]:
    """Memberships stored on a user document.

    Documents created before multi-AMAP support only have the flat fields
    'amap_id' and 'role'; they are read as a single membership.
    """
    if doc.get("memberships"):
        return doc["memberships"]
    if doc.get("amap_id") and doc.get("role"):
        return [{"amap_id": doc["amap_id"], "roles": [doc["role"]]}]
    return []


def resolve_context(
    memberships: list[dict], amap_id: str | None, role: str | None
) -> tuple[str | None, str | None]:
    """Pick the active AMAP and role of a request.

    Without headers: the first AMAP and its first role. A header that does not
    match one of the user's memberships is refused (403), so a user can never
    act in an AMAP or role they do not hold.
    """
    if not memberships:
        return None, None
    if amap_id:
        found = next((m for m in memberships if m["amap_id"] == amap_id), None)
        if found is None:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not a member of this AMAP")
    else:
        found = memberships[0]
    roles = [str(Role(r).value) for r in found["roles"]]
    if role:
        if role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Role not held in this AMAP")
        return found["amap_id"], role
    return found["amap_id"], roles[0] if roles else None


async def to_public(doc: dict, amap_id: str | None = None, role: str | None = None) -> UserPublic:
    memberships = memberships_of(doc)
    active_amap, active_role = resolve_context(memberships, amap_id, role)
    ids = [m["amap_id"] for m in memberships]
    names = {a["_id"]: a.get("name", "") async for a in get_db().amaps.find({"_id": {"$in": ids}})}
    return UserPublic(
        id=str(doc["_id"]),
        name=doc["name"],
        email=doc["email"],
        memberships=[
            Membership(amap_id=m["amap_id"], amap_name=names.get(m["amap_id"], ""), roles=m["roles"])
            for m in memberships
        ],
        amap_id=active_amap,
        role=active_role,
    )


async def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    x_amap_id: str | None = Header(default=None),
    x_role: str | None = Header(default=None),
) -> UserPublic:
    user_id = decode_token(creds.credentials) if creds else None
    if not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    doc = await get_db().users.find_one({"_id": ObjectId(user_id)})
    if not doc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return await to_public(doc, x_amap_id, x_role)


def require_roles(*roles: Role):
    """Dependency factory: Depends(require_roles(Role.producer)) limits an endpoint
    to the given roles, checked against the role the user is acting in."""

    async def check(user: UserPublic = Depends(current_user)) -> UserPublic:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Role not allowed")
        return user

    return check


def members_filter(amap_id: str, role: Role | str | None = None) -> dict:
    """MongoDB filter for the users of an AMAP, optionally with a given role there.

    Use it instead of {"amap_id": ..., "role": ...} when querying the users
    collection, for example to notify every producer of an AMAP:
        db.users.find(members_filter(user.amap_id, Role.producer))
    """
    match: dict = {"amap_id": amap_id}
    legacy: dict = {"amap_id": amap_id}  # documents still in the single-AMAP format
    if role is not None:
        match["roles"] = legacy["role"] = Role(role).value
    return {"$or": [{"memberships": {"$elemMatch": match}}, legacy]}


def roles_in(doc: dict, amap_id: str) -> list[str]:
    """Roles a user document holds in one AMAP (empty if not a member)."""
    for m in memberships_of(doc):
        if m["amap_id"] == amap_id:
            return list(m["roles"])
    return []
