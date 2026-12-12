from fastapi import APIRouter, Depends, HTTPException, status

from ..db import get_db
from ..deps import current_user, to_public
from ..schemas import LoginIn, TokenOut, UserPublic
from ..security import create_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
async def login(body: LoginIn):
    doc = await get_db().users.find_one({"email": body.email.lower()})
    if not doc or not verify_password(body.password, doc["password_hash"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return TokenOut(access_token=create_token(str(doc["_id"])), user=await to_public(doc))


@router.get("/me", response_model=UserPublic)
async def me(user: UserPublic = Depends(current_user)):
    return user
