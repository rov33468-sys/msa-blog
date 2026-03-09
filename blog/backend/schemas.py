from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ContentCreate(BaseModel):
    title: str
    excerpt: Optional[str] = ""
    body: Optional[str] = ""
    thumbnail: Optional[str] = ""
    category: Optional[str] = "General"
    author: Optional[str] = "MSS Team"
    read_time: Optional[int] = 5
    is_featured: Optional[bool] = False
    is_published: Optional[bool] = True
    publish_date: Optional[datetime] = None
    # Event-specific
    event_date: Optional[datetime] = None
    event_location: Optional[str] = ""


class ContentUpdate(BaseModel):
    title: Optional[str] = None
    excerpt: Optional[str] = None
    body: Optional[str] = None
    thumbnail: Optional[str] = None
    category: Optional[str] = None
    author: Optional[str] = None
    read_time: Optional[int] = None
    is_featured: Optional[bool] = None
    is_published: Optional[bool] = None
    publish_date: Optional[datetime] = None
    event_date: Optional[datetime] = None
    event_location: Optional[str] = None


class ContentResponse(BaseModel):
    id: int
    title: str
    slug: str
    excerpt: str
    body: str
    thumbnail: str
    category: str
    author: str
    read_time: int
    is_featured: bool
    is_published: bool
    publish_date: Optional[datetime]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    event_date: Optional[datetime] = None
    event_location: Optional[str] = None

    class Config:
        from_attributes = True
