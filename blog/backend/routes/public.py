import re
from datetime import datetime
from typing import Literal
from fastapi import APIRouter, Request, Depends, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, func, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..models import Blog, Event, Feature

ContentType = Literal["blogs", "events", "features"]

router = APIRouter()
templates = Jinja2Templates(directory="templates")

MODEL_MAP = {
    "blogs": Blog,
    "events": Event,
    "features": Feature,
}

CONTENT_TYPES = {
    "blogs": {"title": "Blogs", "subtitle": "Insights, tutorials, and stories from the MSS community"},
    "events": {"title": "Events", "subtitle": "Workshops, hackathons, and meetups powered by innovation"},
    "features": {"title": "Features", "subtitle": "Spotlights on projects, achievements, and breakthroughs"},
}


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text


async def get_categories(db: AsyncSession, model):
    result = await db.execute(
        select(model.category, func.count(model.id))
        .where(model.is_published == True)
        .group_by(model.category)
    )
    return result.all()


async def get_featured(db: AsyncSession):
    """Get one featured post from any content type."""
    for model in [Blog, Event, Feature]:
        result = await db.execute(
            select(model)
            .where(model.is_published == True, model.is_featured == True)
            .order_by(desc(model.publish_date))
            .limit(1)
        )
        item = result.scalar_one_or_none()
        if item:
            content_type = model.__tablename__
            return item, content_type
    # Fallback: latest blog
    result = await db.execute(
        select(Blog).where(Blog.is_published == True).order_by(desc(Blog.publish_date)).limit(1)
    )
    item = result.scalar_one_or_none()
    return item, "blogs"


async def get_latest_posts(db: AsyncSession, limit=6):
    """Get latest posts across all content types."""
    posts = []
    for model_name, model in MODEL_MAP.items():
        result = await db.execute(
            select(model)
            .where(model.is_published == True)
            .order_by(desc(model.publish_date))
            .limit(limit)
        )
        items = result.scalars().all()
        for item in items:
            posts.append({"item": item, "type": model_name})
    posts.sort(key=lambda x: x["item"].publish_date or datetime.min, reverse=True)
    return posts[:limit]


async def get_popular_posts(db: AsyncSession, limit=4):
    """Get popular posts (featured ones or latest)."""
    posts = []
    for model_name, model in MODEL_MAP.items():
        result = await db.execute(
            select(model)
            .where(model.is_published == True)
            .order_by(desc(model.publish_date))
            .limit(2)
        )
        items = result.scalars().all()
        for item in items:
            posts.append({"item": item, "type": model_name})
    return posts[:limit]


# ---- HOMEPAGE ----
@router.get("/", response_class=HTMLResponse)
async def homepage(request: Request, db: AsyncSession = Depends(get_db)):
    featured_item, featured_type = await get_featured(db)
    latest = await get_latest_posts(db, limit=6)
    popular = await get_popular_posts(db, limit=4)

    # Gather all categories
    categories = {}
    for model_name, model in MODEL_MAP.items():
        cats = await get_categories(db, model)
        for cat_name, count in cats:
            if cat_name in categories:
                categories[cat_name] += count
            else:
                categories[cat_name] = count

    return templates.TemplateResponse("index.html", {
        "request": request,
        "featured": featured_item,
        "featured_type": featured_type,
        "latest": latest,
        "popular": popular,
        "categories": categories,
        "current_page": "home",
    })


# ---- LISTING PAGES ----
@router.get("/{content_type}", response_class=HTMLResponse)
async def listing_page(
    content_type: ContentType,
    request: Request,
    page: int = Query(1, ge=1),
    search: str = Query("", max_length=100),
    category: str = Query(""),
    db: AsyncSession = Depends(get_db),
):

    model = MODEL_MAP[content_type]
    per_page = 9
    offset = (page - 1) * per_page

    query = select(model).where(model.is_published == True)

    if search:
        query = query.where(
            or_(model.title.ilike(f"%{search}%"), model.excerpt.ilike(f"%{search}%"))
        )
    if category:
        query = query.where(model.category == category)

    query = query.order_by(desc(model.publish_date))

    # Total count
    count_q = select(func.count(model.id)).where(model.is_published == True)
    if search:
        count_q = count_q.where(or_(model.title.ilike(f"%{search}%"), model.excerpt.ilike(f"%{search}%")))
    if category:
        count_q = count_q.where(model.category == category)
    total_result = await db.execute(count_q)
    total = total_result.scalar()

    result = await db.execute(query.offset(offset).limit(per_page))
    items = result.scalars().all()

    categories_result = await get_categories(db, model)
    categories = {name: count for name, count in categories_result}

    info = CONTENT_TYPES.get(content_type, {})
    has_more = (offset + per_page) < total

    return templates.TemplateResponse("listing.html", {
        "request": request,
        "items": items,
        "content_type": content_type,
        "title": info.get("title", content_type.title()),
        "subtitle": info.get("subtitle", ""),
        "page": page,
        "total": total,
        "has_more": has_more,
        "search": search,
        "category": category,
        "categories": categories,
        "current_page": content_type,
    })


# ---- DETAIL PAGES ----
@router.get("/{content_type}/{slug}", response_class=HTMLResponse)
async def detail_page(
    content_type: ContentType,
    slug: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    model = MODEL_MAP[content_type]
    result = await db.execute(select(model).where(model.slug == slug, model.is_published == True))
    item = result.scalar_one_or_none()

    if not item:
        return templates.TemplateResponse("404.html", {"request": request, "current_page": ""}, status_code=404)

    # Related posts
    related_result = await db.execute(
        select(model)
        .where(model.is_published == True, model.id != item.id, model.category == item.category)
        .order_by(desc(model.publish_date))
        .limit(3)
    )
    related = related_result.scalars().all()

    return templates.TemplateResponse("detail.html", {
        "request": request,
        "item": item,
        "content_type": content_type,
        "related": related,
        "current_page": content_type,
    })


# ---- JSON API (for AJAX load-more / search) ----
@router.get("/api/{content_type}")
async def api_listing(
    content_type: str,
    page: int = Query(1, ge=1),
    search: str = Query("", max_length=100),
    category: str = Query(""),
    db: AsyncSession = Depends(get_db),
):
    if content_type not in MODEL_MAP:
        return {"error": "Invalid content type"}

    model = MODEL_MAP[content_type]
    per_page = 9
    offset = (page - 1) * per_page

    query = select(model).where(model.is_published == True)
    if search:
        query = query.where(or_(model.title.ilike(f"%{search}%"), model.excerpt.ilike(f"%{search}%")))
    if category:
        query = query.where(model.category == category)

    query = query.order_by(desc(model.publish_date))

    count_q = select(func.count(model.id)).where(model.is_published == True)
    if search:
        count_q = count_q.where(or_(model.title.ilike(f"%{search}%"), model.excerpt.ilike(f"%{search}%")))
    if category:
        count_q = count_q.where(model.category == category)
    total_result = await db.execute(count_q)
    total = total_result.scalar()

    result = await db.execute(query.offset(offset).limit(per_page))
    items = result.scalars().all()

    has_more = (offset + per_page) < total

    data = []
    for item in items:
        d = {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "excerpt": item.excerpt,
            "thumbnail": item.thumbnail,
            "category": item.category,
            "author": item.author,
            "read_time": item.read_time,
            "publish_date": item.publish_date.isoformat() if item.publish_date else None,
        }
        if content_type == "events":
            d["event_date"] = item.event_date.isoformat() if item.event_date else None
            d["event_location"] = item.event_location
        data.append(d)

    return {"items": data, "total": total, "has_more": has_more, "page": page}
