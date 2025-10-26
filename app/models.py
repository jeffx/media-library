from __future__ import annotations
from datetime import datetime, date
from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, Boolean, Text, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base

class MediaType(Base):
    __tablename__ = 'media_type'
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    label: Mapped[str] = mapped_column(String, nullable=False)
    items: Mapped[list['Item']] = relationship(back_populates='media_type')

class Item(Base):
    __tablename__ = 'item'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    media_type_id: Mapped[int] = mapped_column(ForeignKey('media_type.id'), nullable=False)
    subtitle: Mapped[Optional[str]] = mapped_column(String)
    year: Mapped[Optional[int]] = mapped_column(Integer)
    edition: Mapped[Optional[str]] = mapped_column(String)
    publisher_or_label: Mapped[Optional[str]] = mapped_column(String)
    upc_or_isbn: Mapped[Optional[str]] = mapped_column(String)
    language: Mapped[Optional[str]] = mapped_column(String)
    runtime_minutes: Mapped[Optional[int]] = mapped_column(Integer)
    disc_count: Mapped[Optional[int]] = mapped_column(Integer)
    volume_number: Mapped[Optional[int]] = mapped_column(Integer)
    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    media_type: Mapped['MediaType'] = relationship(back_populates='items')
    copies: Mapped[list['Copy']] = relationship(back_populates='item', cascade='all, delete-orphan')
    creators: Mapped[list['ItemCreator']] = relationship(back_populates='item', cascade='all, delete-orphan')
    series_memberships: Mapped[list['SeriesItem']] = relationship(back_populates='item', cascade='all, delete-orphan')
    collection_memberships: Mapped[list['CollectionItem']] = relationship(back_populates='item', cascade='all, delete-orphan')
    tags: Mapped[list['ItemTag']] = relationship(back_populates='item', cascade='all, delete-orphan')

class Location(Base):
    __tablename__ = 'location'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey('location.id'))
    parent: Mapped[Optional['Location']] = relationship(remote_side=[id])
    copies: Mapped[list['Copy']] = relationship(back_populates='location')

class Copy(Base):
    __tablename__ = 'copy'
    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey('item.id'), nullable=False)
    acquired_date: Mapped[Optional[date]] = mapped_column(Date)
    condition: Mapped[Optional[str]] = mapped_column(String)
    location_id: Mapped[Optional[int]] = mapped_column(ForeignKey('location.id'))
    barcode: Mapped[Optional[str]] = mapped_column(String)
    purchase_price_cents: Mapped[Optional[int]] = mapped_column(Integer)
    currency: Mapped[Optional[str]] = mapped_column(String, default='USD')
    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    item: Mapped['Item'] = relationship(back_populates='copies')
    location: Mapped[Optional['Location']] = relationship(back_populates='copies')

class Creator(Base):
    __tablename__ = 'creator'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    sort_name: Mapped[Optional[str]] = mapped_column(String)
    is_group: Mapped[bool] = mapped_column(Boolean, default=False)
    item_links: Mapped[list['ItemCreator']] = relationship(back_populates='creator')

class ItemCreator(Base):
    __tablename__ = 'item_creator'
    item_id: Mapped[int] = mapped_column(ForeignKey('item.id'), primary_key=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey('creator.id'), primary_key=True)
    role: Mapped[str] = mapped_column(String, primary_key=True)
    position: Mapped[Optional[int]] = mapped_column(Integer)
    item: Mapped['Item'] = relationship(back_populates='creators')
    creator: Mapped['Creator'] = relationship(back_populates='item_links')

class Series(Base):
    __tablename__ = 'series'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    items: Mapped[list['SeriesItem']] = relationship(back_populates='series', cascade='all, delete-orphan')

class SeriesItem(Base):
    __tablename__ = 'series_item'
    series_id: Mapped[int] = mapped_column(ForeignKey('series.id'), primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey('item.id'), primary_key=True)
    position: Mapped[Optional[int]] = mapped_column(Integer)
    series: Mapped['Series'] = relationship(back_populates='items')
    item: Mapped['Item'] = relationship(back_populates='series_memberships')

class Collection(Base):
    __tablename__ = 'collection'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    items: Mapped[list['CollectionItem']] = relationship(back_populates='collection', cascade='all, delete-orphan')

class CollectionItem(Base):
    __tablename__ = 'collection_item'
    collection_id: Mapped[int] = mapped_column(ForeignKey('collection.id'), primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey('item.id'), primary_key=True)
    position: Mapped[Optional[int]] = mapped_column(Integer)
    collection: Mapped['Collection'] = relationship(back_populates='items')
    item: Mapped['Item'] = relationship(back_populates='collection_memberships')

class Tag(Base):
    __tablename__ = 'tag'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    items: Mapped[list['ItemTag']] = relationship(back_populates='tag', cascade='all, delete-orphan')

class ItemTag(Base):
    __tablename__ = 'item_tag'
    item_id: Mapped[int] = mapped_column(ForeignKey('item.id'), primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey('tag.id'), primary_key=True)
    item: Mapped['Item'] = relationship(back_populates='tags')
    tag: Mapped['Tag'] = relationship(back_populates='items')
