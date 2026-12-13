"""US1: private catalogue, scoped to authenticated producer and AMAP."""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from pydantic import ValidationError
from pymongo import ReturnDocument

from ..catalogue_models import ProductIn, ProductList, ProductOut
from ..db import get_db
from ..deps import require_roles
from ..schemas import Role, UserPublic

router = APIRouter(prefix="/catalogue", tags=["catalogue (S1-US1)"])
image_router = APIRouter(prefix="/catalogue-images", tags=["catalogue images"])
IMAGES = Path(__file__).resolve().parents[2] / "assets" / "products"
IMAGE_PREFIX = "/api/catalogue-images/"
producer = Depends(require_roles(Role.producer))

@image_router.get("/{filename}")
async def get_image(filename: str):
    if not re.fullmatch(r"[a-f0-9]{64}\.webp", filename) or not (IMAGES / filename).is_file():
        raise HTTPException(404, "image_not_found")
    return FileResponse(IMAGES / filename, media_type="image/webp",
                        headers={"Cache-Control": "public, max-age=31536000, immutable"})

def scope(user: UserPublic) -> dict:
    # Adapt this boundary to the revised authenticated AMAP context later.
    return {"producer_id": user.id, "amap_id": user.amap_id}

def collection():
    return get_db().products

async def validate_product(body: ProductIn, user: UserPublic, product_id: str | None = None):
    filename = body.image_path.removeprefix(IMAGE_PREFIX)
    if (not body.image_path.startswith(IMAGE_PREFIX) or not re.fullmatch(r"[a-f0-9]{64}\.webp", filename)
            or not filename or not (IMAGES / filename).is_file()):
        raise HTTPException(422, "invalid_image")
    # Sprint 1 components are simple products only, preventing nested cycles.
    for component in body.components:
        child = await collection().find_one({"_id": component.product_id, **scope(user)})
        if (component.product_id == product_id or not child or child["kind"] != "simple"
                or child["delivery_unit"] != component.unit):
            raise HTTPException(422, "invalid_component")
    if product_id:
        parent = await collection().find_one({**scope(user), "components.product_id": product_id})
        if parent:
            existing = await collection().find_one({"_id": product_id, **scope(user)})
            if body.kind != "simple" or body.delivery_unit != existing["delivery_unit"]:
                raise HTTPException(409, "component_in_use")

def public(doc: dict) -> ProductOut:
    return ProductOut(**{k: v for k, v in doc.items() if k != "_id"}, id=doc["_id"])

@router.post("/images", status_code=201)
async def upload_image(request: Request, user: UserPublic = producer):
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 5 * 1024 * 1024:
            raise HTTPException(413, "image_too_large")
    try:
        with Image.open(BytesIO(data)) as photo:
            if photo.format not in {"JPEG", "PNG", "WEBP"} or photo.width * photo.height > 20_000_000:
                raise ValueError()
            photo.verify()
        # Verification may not decode all pixels; catch decode failures too.
        with Image.open(BytesIO(data)) as photo:
            output = BytesIO()
            photo.convert("RGB").save(output, format="WEBP", quality=90)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(422, "invalid_image")
    # Re-encode without metadata; content hashes keep snapshot URLs immutable.
    content = output.getvalue()
    filename = sha256(content).hexdigest() + ".webp"
    IMAGES.mkdir(parents=True, exist_ok=True)
    temporary = IMAGES / (str(uuid4()) + ".tmp")
    try:
        temporary.write_bytes(content)
        temporary.replace(IMAGES / filename)
    finally:
        temporary.unlink(missing_ok=True)
    return {"image_path": IMAGE_PREFIX + filename}

@router.get("", response_model=ProductList)
async def list_items(user: UserPublic = producer):
    return ProductList(items=[public(d) async for d in collection().find(scope(user)).sort("name", 1)])

@router.post("", response_model=ProductOut, status_code=201)
async def create_product(body: ProductIn, user: UserPublic = producer):
    await validate_product(body, user)
    now = datetime.now(timezone.utc).isoformat()
    doc = {"_id": str(uuid4()), **scope(user), **body.model_dump(mode="json"),
           "version": 1, "created_at": now, "updated_at": now}
    await collection().insert_one(doc)
    return public(doc)

@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: str, user: UserPublic = producer):
    doc = await collection().find_one({"_id": product_id, **scope(user)})
    if not doc:
        raise HTTPException(404, "product_not_found")
    return public(doc)

@router.patch("/{product_id}", response_model=ProductOut)
async def update_product(product_id: str, body: dict, user: UserPublic = producer):
    """Partial update; expected_version prevents overwriting another edit."""
    existing = await collection().find_one({"_id": product_id, **scope(user)})
    if not existing:
        raise HTTPException(404, "product_not_found")
    expected = body.pop("expected_version", None)
    if type(expected) is not int or expected != existing["version"]:
        raise HTTPException(409, "stale_product")
    try:
        merged = ProductIn.model_validate({**{k: existing[k] for k in ProductIn.model_fields}, **body})
    except ValidationError:
        raise HTTPException(422, "invalid_product")
    await validate_product(merged, user, product_id)
    doc = await collection().find_one_and_update(
        {"_id": product_id, **scope(user), "version": expected},
        {"$set": {**merged.model_dump(mode="json"), "updated_at": datetime.now(timezone.utc).isoformat()},
         "$inc": {"version": 1}}, return_document=ReturnDocument.AFTER,
    )
    if not doc:
        raise HTTPException(409, "stale_product")
    return public(doc)
