"""Demo data for development. Run from app/backend:  python -m amaply_api.seed

Creates two AMAPs and three users. Two of them show the SRS rules on accounts:
one account may hold several roles (FR-02) and belong to several AMAPs (FR-03).
Passwords are for local development only.
"""

import asyncio

from . import db
from .security import hash_password

PASSWORD = "amaply123"
AMAPS = [
    ("amap-porto", "AMAP Porto"),
    ("amap-braga", "AMAP Braga"),
]
USERS = [
    # AMAP manager who is also a co-producer of the same AMAP (SRS 2.2: "a co-producer can also be the coordinator")
    ("Ana Coordinator", "coordinator@example.com",
     [{"amap_id": "amap-porto", "roles": ["coordinator", "coproducer"]}]),
    # Producer in Porto who is a co-producer in Braga (SRS 2.2 example)
    ("Paulo Producer", "producer@example.com",
     [{"amap_id": "amap-porto", "roles": ["producer"]},
      {"amap_id": "amap-braga", "roles": ["coproducer"]}]),
    ("Clara Co-producer", "coproducer@example.com",
     [{"amap_id": "amap-porto", "roles": ["coproducer"]}]),
]


async def main() -> None:
    db.connect()
    await db.ensure_indexes()
    database = db.get_db()
    for amap_id, name in AMAPS:
        await database.amaps.update_one({"_id": amap_id}, {"$set": {"name": name}}, upsert=True)
    for name, email, memberships in USERS:
        first = memberships[0]
        await database.users.update_one(
            {"email": email},
            {"$set": {
                "name": name,
                "memberships": memberships,
                # Transitional copy of the first membership in the old single-AMAP fields,
                # so story branches written before this change keep working until merged.
                # Remove once every story uses members_filter / roles_in (deps.py).
                "amap_id": first["amap_id"],
                "role": first["roles"][0],
                "password_hash": hash_password(PASSWORD),
            }},
            upsert=True,
        )
    print(f"Seeded {len(AMAPS)} AMAPs and {len(USERS)} users (password: {PASSWORD})")
    await db.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
