from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from ..deps import get_db
from .. import models
from ..schemas import CopyCreate, CopyUpdate, CopyRead
from ..security import require_api_key

router = APIRouter(prefix='/copies', tags=['copies'])

def _get_copy_or_404(db: Session, copy_id: int) -> models.Copy:
    c = db.get(models.Copy, copy_id)
    if not c:
        raise HTTPException(status_code=404, detail='Copy not found')
    return c

@router.get('', response_model=List[CopyRead])
def list_copies(
    item_id: int | None = None,
    location_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(models.Copy)
    if item_id:
        stmt = stmt.where(models.Copy.item_id == item_id)
    if location_id:
        stmt = stmt.where(models.Copy.location_id == location_id)
    stmt = stmt.order_by(models.Copy.id).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()

@router.post('', response_model=CopyRead, status_code=201)
def create_copy(payload: CopyCreate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    if not db.get(models.Item, payload.item_id):
        raise HTTPException(status_code=400, detail='item_id does not exist')
    copy = models.Copy(**payload.model_dump(exclude_unset=True))
    db.add(copy)
    db.commit()
    db.refresh(copy)
    return copy

@router.get('/{copy_id}', response_model=CopyRead)
def get_copy(copy_id: int, db: Session = Depends(get_db)):
    return _get_copy_or_404(db, copy_id)

@router.put('/{copy_id}', response_model=CopyRead)
def update_copy(copy_id: int, payload: CopyUpdate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    c = _get_copy_or_404(db, copy_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.delete('/{copy_id}', status_code=204)
def delete_copy(copy_id: int, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    c = _get_copy_or_404(db, copy_id)
    db.delete(c)
    db.commit()
    return None
