from pymongo import AsyncMongoClient

from .config import settings

_client: AsyncMongoClient | None = None


def connect() -> AsyncMongoClient:
    global _client
    _client = AsyncMongoClient(settings.mongo_url, serverSelectionTimeoutMS=3000)
    return _client


def get_db():
    assert _client is not None, "Database client not initialised"
    return _client[settings.db_name]


async def disconnect() -> None:
    if _client is not None:
        await _client.close()


async def ensure_indexes() -> None:
    db = get_db()
    await db.users.create_index("email", unique=True)
    await db.users.create_index("memberships.amap_id")
    await db.products.create_index([("amap_id", 1), ("producer_id", 1), ("name", 1)])
    await db.subscription_allocations.create_index([("amap_id", 1), ("producer_id", 1), ("delivery_date", 1)])
    await db.deliveries.create_index([("amap_id", 1), ("producer_id", 1), ("period_id", 1)])
    await db.deliveries.create_index("notification_pending")
    await db.offers.create_index([("amap_id", 1), ("producer_id", 1), ("period_id", 1)])
    await db.subscription_allocations.create_index([("amap_id", 1), ("period_id", 1), ("status", 1)])
    await db.deliveries.create_index([("amap_id", 1), ("period_id", 1)])
    await db.notifications.create_index([("user_id", 1), ("created_at", -1)])
