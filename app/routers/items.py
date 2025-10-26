from __future__ import annotations
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from ..deps import get_db
from .. import models
from ..schemas import ItemCreate, ItemUpdate, ItemRead, ItemCreatorLink, TagRead
from ..security import require_api_key

router = APIRouter(prefix='/items', tags=['items'])

@router.get('', response_model=List[ItemRead])
def list_items(
    q: Optional[str] = Query(default=None, description='Search by title'),
    media_type_id: Optional[int] = None,
    tag_id: Optional[int] = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(models.Item)
    if q:
        stmt = stmt.where(models.Item.title.ilike(f'%{q}%'))
    if media_type_id:
        stmt = stmt.where(models.Item.media_type_id == media_type_id)
    if tag_id:
        stmt = stmt.join(models.ItemTag).where(models.ItemTag.tag_id == tag_id)
    stmt = stmt.order_by(models.Item.title).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()

@router.post('', response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    item = models.Item(**payload.model_dump(exclude_unset=True, exclude={'tag_ids'}))
    db.add(item)
    db.flush()
    if payload.tag_ids:
        for tid in payload.tag_ids:
            if not db.get(models.Tag, tid):
                raise HTTPException(status_code=400, detail=f'Tag {tid} does not exist')
            db.add(models.ItemTag(item_id=item.id, tag_id=tid))
    db.commit()
    db.refresh(item)
    return item

def _get_item_or_404(db: Session, item_id: int) -> models.Item:
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail='Item not found')
    return item

@router.get('/{item_id}', response_model=ItemRead)
def get_item(item_id: int, db: Session = Depends(get_db)):
    return _get_item_or_404(db, item_id)

@router.put('/{item_id}', response_model=ItemRead)
def update_item(item_id: int, payload: ItemUpdate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    item = _get_item_or_404(db, item_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.delete('/{item_id}', status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = _get_item_or_404(db, item_id)
    db.delete(item)
    db.commit()
    return None

@router.get('/{item_id}/tags', response_model=List[TagRead])
def get_item_tags(item_id: int, db: Session = Depends(get_db)):
    _ = _get_item_or_404(db, item_id)
    q = (
        select(models.Tag)
        .join(models.ItemTag, models.ItemTag.tag_id == models.Tag.id)
        .where(models.ItemTag.item_id == item_id)
        .order_by(models.Tag.name)
    )
    return db.execute(q).scalars().all()

@router.post('/{item_id}/tags/{tag_id}', status_code=204)
def add_item_tag(item_id: int, tag_id: int, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    _ = _get_item_or_404(db, item_id)
    tag = db.get(models.Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail='Tag not found')
    link = db.get(models.ItemTag, {'item_id': item_id, 'tag_id': tag_id})
    if not link:
        db.add(models.ItemTag(item_id=item_id, tag_id=tag_id))
        db.commit()
    return None

@router.delete('/{item_id}/tags/{tag_id}', status_code=204)
def remove_item_tag(item_id: int, tag_id: int, db: Session = Depends(get_db)):
    link = db.get(models.ItemTag, {'item_id': item_id, 'tag_id': tag_id})
    if link:
        db.delete(link)
        db.commit()
    return None

@router.get('/{item_id}/creators', response_model=List[ItemCreatorLink])
def get_item_creators(item_id: int, db: Session = Depends(get_db)):
    _ = _get_item_or_404(db, item_id)
    rows = db.execute(select(models.ItemCreator).where(models.ItemCreator.item_id == item_id).order_by(models.ItemCreator.position)).scalars().all()
    return [ItemCreatorLink(creator_id=r.creator_id, role=r.role, position=r.position) for r in rows]

@router.post('/{item_id}/creators', status_code=204)
def set_item_creators(item_id: int, links: List[ItemCreatorLink], db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    _ = _get_item_or_404(db, item_id)
    db.query(models.ItemCreator).filter(models.ItemCreator.item_id == item_id).delete()
    for link in links:
        if not db.get(models.Creator, link.creator_id):
            raise HTTPException(status_code=400, detail=f'Creator {link.creator_id} does not exist')
        db.add(models.ItemCreator(item_id=item_id, creator_id=link.creator_id, role=link.role, position=link.position))
    db.commit()
    return None