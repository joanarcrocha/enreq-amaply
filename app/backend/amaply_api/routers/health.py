from fastapi import APIRouter

from ..db import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    await get_db().command("ping")
    return {"status": "ok"}
