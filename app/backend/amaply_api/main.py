from contextlib import asynccontextmanager
import asyncio

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import db
from .config import settings
from .routers import (auth, billing, catalogue, deliveries, health, kpis,
                      notifications, offers, periods, subscriptions)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect()
    try:
        await db.ensure_indexes()
    except Exception as exc:  # MongoDB down: the API still starts, /api/health reports it
        print(f"[amaply] MongoDB not reachable yet: {exc}")
    outbox = asyncio.create_task(deliveries.retry_notifications())
    try:
        yield
    finally:
        outbox.cancel()
        await asyncio.gather(outbox, return_exceptions=True)
        await db.disconnect()


app = FastAPI(
    title="amaply API",
    version="0.1.0",
    description="REST API of the amaply platform (Sprint 1). Interactive docs at /docs.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"]
)

api = APIRouter(prefix="/api")
for module in (health, auth, notifications, catalogue, periods, offers,
               subscriptions, billing, deliveries, kpis):
    api.include_router(module.router)
app.include_router(api)
app.include_router(catalogue.image_router, prefix="/api")
