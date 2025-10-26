from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from ..deps import get_db
from .. import models
from ..schemas import (
    MediaTypeRead,
    TagCreate, TagUpdate, TagRead,
    LocationCreate, LocationUpdate, LocationRead,
    CreatorCreate, CreatorUpdate, CreatorRead
)
from ..security import require_api_key

router = APIRouter(prefix='/lookup', tags=['lookup'])

@router.get('/media-types', response_model=List[MediaTypeRead])
def list_media_types(db: Session = Depends(get_db)):
    return db.execute(select(models.MediaType).order_by(models.MediaType.id)).scalars().all()

@router.get('/tags', response_model=List[TagRead])
def list_tags(db: Session = Depends(get_db)):
    return db.execute(select(models.Tag).order_by(models.Tag.name)).scalars().all()

@router.post('/tags', response_model=TagRead, status_code=201)
def create_tag(payload: TagCreate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    tag = models.Tag(name=payload.name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag

@router.put('/tags/{tag_id}', response_model=TagRead)
def update_tag(tag_id: int, payload: TagUpdate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    tag = db.get(models.Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail='Tag not found')
    tag.name = payload.name
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag

@router.delete('/tags/{tag_id}', status_code=204)
def delete_tag(tag_id: int, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    tag = db.get(models.Tag, tag_id)
    if tag:
        db.delete(tag)
        db.commit()
    return None

@router.get('/locations', response_model=List[LocationRead])
def list_locations(db: Session = Depends(get_db)):
    return db.execute(select(models.Location).order_by(models.Location.name)).scalars().all()

@router.post('/locations', response_model=LocationRead, status_code=201)
def create_location(payload: LocationCreate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    loc = models.Location(**payload.model_dump(exclude_unset=True))
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc

@router.put('/locations/{location_id}', response_model=LocationRead)
def update_location(location_id: int, payload: LocationUpdate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    loc = db.get(models.Location, location_id)
    if not loc:
        raise HTTPException(status_code=404, detail='Location not found')
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(loc, k, v)
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc

@router.delete('/locations/{location_id}', status_code=204)
def delete_location(location_id: int, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    loc = db.get(models.Location, location_id)
    if loc:
        db.delete(loc)
        db.commit()
    return None

@router.get('/creators', response_model=List[CreatorRead])
def list_creators(db: Session = Depends(get_db)):
    return db.execute(select(models.Creator).order_by(models.Creator.sort_name.nulls_last(), models.Creator.name)).scalars().all()

@router.post('/creators', response_model=CreatorRead, status_code=201)
def create_creator(payload: CreatorCreate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    c = models.Creator(**payload.model_dump(exclude_unset=True))
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.put('/creators/{creator_id}', response_model=CreatorRead)
def update_creator(creator_id: int, payload: CreatorUpdate, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    c = db.get(models.Creator, creator_id)
    if not c:
        raise HTTPException(status_code=404, detail='Creator not found')
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.delete('/creators/{creator_id}', status_code=204)
def delete_creator(creator_id: int, db: Session = Depends(get_db), _auth=Depends(require_api_key)):
    c = db.get(models.Creator, creator_id)
    if c:
        db.delete(c)
        db.commit()
    return None
