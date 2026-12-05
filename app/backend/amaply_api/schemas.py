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


class UserPublic(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: Role
    amap_id: str  # multi-AMAP: every user belongs to one AMAP and sees only its data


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
