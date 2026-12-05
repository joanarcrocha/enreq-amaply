"""Demo data for development. Run from app/backend:  python -m amaply_api.seed

Creates one AMAP and one user per role. Passwords are for local development only.
"""

import asyncio

from . import db
from .security import hash_password

AMAP_ID = "amap-porto"
PASSWORD = "amaply123"
USERS = [
    ("Ana Coordinator", "coordinator@example.com", "coordinator"),
    ("Paulo Producer", "producer@example.com", "producer"),
    ("Clara Co-producer", "coproducer@example.com", "coproducer"),
]


async def main() -> None:
    db.connect()
    await db.ensure_indexes()
    users = db.get_db().users
    for name, email, role in USERS:
        await users.update_one(
            {"email": email},
            {"$set": {"name": name, "role": role, "amap_id": AMAP_ID,
                      "password_hash": hash_password(PASSWORD)}},
            upsert=True,
        )
    print(f"Seeded {len(USERS)} users in AMAP '{AMAP_ID}' (password: {PASSWORD})")
    await db.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
