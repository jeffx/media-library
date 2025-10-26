from __future__ import annotations
from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel

class MediaTypeRead(BaseModel):
    id: int
    code: str
    label: str
    model_config = {'from_attributes': True}

class LocationBase(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None
class LocationCreate(LocationBase): pass
class LocationUpdate(LocationBase): pass
class LocationRead(LocationBase):
    id: int
    model_config = {'from_attributes': True}

class TagBase(BaseModel):
    name: str
class TagCreate(TagBase): pass
class TagUpdate(TagBase): pass
class TagRead(TagBase):
    id: int
    model_config = {'from_attributes': True}

class CreatorBase(BaseModel):
    name: str
    sort_name: Optional[str] = None
    is_group: bool = False
class CreatorCreate(CreatorBase): pass
class CreatorUpdate(CreatorBase): pass
class CreatorRead(CreatorBase):
    id: int
    model_config = {'from_attributes': True}

class ItemBase(BaseModel):
    title: str
    media_type_id: int
    subtitle: Optional[str] = None
    year: Optional[int] = None
    edition: Optional[str] = None
    publisher_or_label: Optional[str] = None
    upc_or_isbn: Optional[str] = None
    language: Optional[str] = None
    runtime_minutes: Optional[int] = None
    disc_count: Optional[int] = None
    volume_number: Optional[int] = None
    notes: Optional[str] = None
class ItemCreate(ItemBase):
    tag_ids: Optional[List[int]] = None
class ItemUpdate(ItemBase): pass
class ItemRead(ItemBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {'from_attributes': True}
class ItemCreatorLink(BaseModel):
    creator_id: int
    role: str
    position: Optional[int] = None
class ItemWithRelations(ItemRead):
    tags: List[TagRead] = []
    creators: List[ItemCreatorLink] = []

class CopyBase(BaseModel):
    item_id: int
    acquired_date: Optional[date] = None
    condition: Optional[str] = None
    location_id: Optional[int] = None
    barcode: Optional[str] = None
    purchase_price_cents: Optional[int] = None
    currency: Optional[str] = 'USD'
    notes: Optional[str] = None
class CopyCreate(CopyBase): pass
class CopyUpdate(CopyBase): pass
class CopyRead(CopyBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {'from_attributes': True}
