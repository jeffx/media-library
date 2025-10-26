from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, Query, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from .deps import get_db
from . import models

router = APIRouter(prefix="/ui", tags=["ui"])
templates = Jinja2Templates(directory="templates")

PAGE_SIZE_DEFAULT = 24
PAGE_SIZE_MAX = 100

def _page_params(page: int, page_size: int):
    page = max(1, page)
    page_size = min(PAGE_SIZE_MAX, max(1, page_size))
    offset = (page - 1) * page_size
    return page, page_size, offset

@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    # simple redirect to items
    return templates.TemplateResponse("home.html", {"request": request})

@router.get("/items", response_class=HTMLResponse)
def items_list(
    request: Request,
    q: Optional[str] = Query(default=None),
    media_type_id: Optional[int] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=PAGE_SIZE_DEFAULT, ge=1, le=PAGE_SIZE_MAX),
    db: Session = Depends(get_db),
):
    page, page_size, offset = _page_params(page, page_size)

    # base query
    stmt = select(models.Item)
    if q:
        stmt = stmt.where(models.Item.title.ilike(f"%{q}%"))
    if media_type_id:
        stmt = stmt.where(models.Item.media_type_id == media_type_id)
    stmt = stmt.order_by(models.Item.title)

    # total count (quick & simple)
    total = db.execute(stmt).scalars().unique().all()
    total_count = len(total)

    # page slice
    items = total[offset: offset + page_size]

    media_types = db.execute(select(models.MediaType).order_by(models.MediaType.id)).scalars().all()

    ctx = {
        "request": request,
        "items": items,
        "media_types": media_types,
        "q": q or "",
        "media_type_id": int(media_type_id) if media_type_id else None,
        "page": page,
        "page_size": page_size,
        "total_count": total_count,
        "has_prev": page > 1,
        "has_next": offset + page_size < total_count,
    }
    return templates.TemplateResponse("items_list.html", ctx)

@router.get("/items/{item_id}", response_class=HTMLResponse)
def item_detail(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    # fetch tags, creators, copies
    tags = [link.tag for link in item.tags]
    creators = db.execute(
        select(models.ItemCreator).where(models.ItemCreator.item_id == item_id).order_by(models.ItemCreator.position)
    ).scalars().all()
    copies = db.execute(
        select(models.Copy).where(models.Copy.item_id == item_id).order_by(models.Copy.id)
    ).scalars().all()

    ctx = {
        "request": request,
        "item": item,
        "tags": tags,
        "creators": creators,
        "copies": copies,
    }
    return templates.TemplateResponse("item_detail.html", ctx)
