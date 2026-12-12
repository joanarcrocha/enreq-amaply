from enum import Enum

from pydantic import BaseModel, EmailStr


class Role(str, Enum):
    """The three SRS roles. 'coordinator' is the assignment's 'AMAP manager'."""

    producer = "producer"
    coproducer = "coproducer"
    coordinator = "coordinator"


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class Membership(BaseModel):
    """One AMAP the user belongs to and the roles held there.

    SRS FR-02: one account may hold several roles. SRS FR-03: one account may
    belong to several AMAPs. Roles are per AMAP because the SRS (section 2.2)
    gives the example of a producer who is a co-producer of another AMAP.
    """

    amap_id: str
    amap_name: str = ""
    roles: list[Role]


class UserPublic(BaseModel):
    id: str
    name: str
    email: EmailStr
    memberships: list[Membership] = []
    # Active context of this request (chosen in the UI, sent as X-Amap-Id / X-Role).
    # Story code keeps using user.amap_id and user.role as before.
    amap_id: str | None = None
    role: Role | None = None


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class NotificationOut(BaseModel):
    id: str
    message_key: str  # translation key, so the UI can show it in EN or PT
    params: dict = {}
    read: bool
    created_at: str
