import os
import re
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Request, Depends, UploadFile, File, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..models import User, Blog, Event, Feature
from ..schemas import LoginRequest, ContentCreate, ContentUpdate
from ..auth import hash_password, verify_password, create_access_token, get_current_user
from ..config import UPLOAD_DIR

router = APIRouter()
templates = Jinja2Templates(directory="templates")

MODEL_MAP = {
    "blogs": Blog,
    "events": Event,
    "features": Feature,
}


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text


# ---- AUTH ROUTES ----
@router.get("/admin-dashboard", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse("admin_dashboard.html", {"request": request, "current_page": "admin"})


@router.get("/admin-login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    return templates.TemplateResponse("admin_login.html", {"request": request, "current_page": "admin"})


@router.post("/api/auth/login")
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token({"sub": user.username, "user_id": user.id})
    return {"access_token": token, "token_type": "bearer"}


# ---- CRUD ROUTES ----
@router.get("/api/admin/{content_type}")
async def admin_list(
    content_type: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    if content_type not in MODEL_MAP:
        raise HTTPException(status_code=404, detail="Invalid content type")

    model = MODEL_MAP[content_type]
    result = await db.execute(select(model).order_by(desc(model.created_at)))
    items = result.scalars().all()

    data = []
    for item in items:
        d = {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "excerpt": item.excerpt,
            "body": item.body,
            "thumbnail": item.thumbnail,
            "category": item.category,
            "author": item.author,
            "read_time": item.read_time,
            "is_featured": item.is_featured,
            "is_published": item.is_published,
            "publish_date": item.publish_date.isoformat() if item.publish_date else None,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        if content_type == "events":
            d["event_date"] = item.event_date.isoformat() if item.event_date else None
            d["event_location"] = item.event_location or ""
        data.append(d)

    return {"items": data}


@router.post("/api/admin/{content_type}")
async def admin_create(
    content_type: str,
    data: ContentCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    if content_type not in MODEL_MAP:
        raise HTTPException(status_code=404, detail="Invalid content type")

    model = MODEL_MAP[content_type]
    slug = slugify(data.title)

    # Ensure unique slug
    existing = await db.execute(select(model).where(model.slug == slug))
    if existing.scalar_one_or_none():
        slug = f"{slug}-{uuid.uuid4().hex[:6]}"

    item_data = {
        "title": data.title,
        "slug": slug,
        "excerpt": data.excerpt or "",
        "body": data.body or "",
        "thumbnail": data.thumbnail or "",
        "category": data.category or "General",
        "author": data.author or "MSS Team",
        "read_time": data.read_time or 5,
        "is_featured": data.is_featured or False,
        "is_published": data.is_published if data.is_published is not None else True,
        "publish_date": data.publish_date or datetime.now(timezone.utc),
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }

    if content_type == "events":
        item_data["event_date"] = data.event_date
        item_data["event_location"] = data.event_location or ""

    item = model(**item_data)
    db.add(item)
    await db.commit()
    await db.refresh(item)

    return {"message": "Created successfully", "id": item.id, "slug": item.slug}


@router.put("/api/admin/{content_type}/{item_id}")
async def admin_update(
    content_type: str,
    item_id: int,
    data: ContentUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    if content_type not in MODEL_MAP:
        raise HTTPException(status_code=404, detail="Invalid content type")

    model = MODEL_MAP[content_type]
    result = await db.execute(select(model).where(model.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    update_data = data.model_dump(exclude_none=True)
    if "title" in update_data:
        update_data["slug"] = slugify(update_data["title"])

    update_data["updated_at"] = datetime.now(timezone.utc)

    for key, value in update_data.items():
        if hasattr(item, key):
            setattr(item, key, value)

    await db.commit()
    await db.refresh(item)

    return {"message": "Updated successfully", "id": item.id}


@router.delete("/api/admin/{content_type}/{item_id}")
async def admin_delete(
    content_type: str,
    item_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    if content_type not in MODEL_MAP:
        raise HTTPException(status_code=404, detail="Invalid content type")

    model = MODEL_MAP[content_type]
    result = await db.execute(select(model).where(model.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    await db.delete(item)
    await db.commit()

    return {"message": "Deleted successfully"}


# ---- FILE UPLOAD ----
@router.post("/api/admin/upload")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    return {"url": f"/static/uploads/{filename}"}
