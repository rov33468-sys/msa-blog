from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from .database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=_utcnow)


class Blog(Base):
    __tablename__ = "blogs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    excerpt = Column(String(500), default="")
    body = Column(Text, default="")
    thumbnail = Column(String(500), default="")
    category = Column(String(100), default="General")
    author = Column(String(100), default="MSS Team")
    read_time = Column(Integer, default=5)
    is_featured = Column(Boolean, default=False)
    is_published = Column(Boolean, default=True)
    publish_date = Column(DateTime, default=_utcnow)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    excerpt = Column(String(500), default="")
    body = Column(Text, default="")
    thumbnail = Column(String(500), default="")
    category = Column(String(100), default="Workshop")
    author = Column(String(100), default="MSS Team")
    read_time = Column(Integer, default=5)
    is_featured = Column(Boolean, default=False)
    is_published = Column(Boolean, default=True)
    publish_date = Column(DateTime, default=_utcnow)
    event_date = Column(DateTime, nullable=True)
    event_location = Column(String(200), default="")
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class Feature(Base):
    __tablename__ = "features"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    excerpt = Column(String(500), default="")
    body = Column(Text, default="")
    thumbnail = Column(String(500), default="")
    category = Column(String(100), default="Highlight")
    author = Column(String(100), default="MSS Team")
    read_time = Column(Integer, default=5)
    is_featured = Column(Boolean, default=False)
    is_published = Column(Boolean, default=True)
    publish_date = Column(DateTime, default=_utcnow)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)
