from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional, List


class ChannelResponse(BaseModel):
    id: UUID
    name: str
    handle: Optional[str]
    platform: str
    external_id: Optional[str]
    description: Optional[str]
    category: Optional[str]
    color: str
    subscriber_count: int
    total_views: int
    video_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class VideoResponse(BaseModel):
    id: UUID
    channel_id: UUID
    title: str
    external_id: Optional[str]
    published_at: Optional[datetime]
    views: int
    likes: int
    comments: int
    duration_secs: int
    tags: Optional[List[str]] = []

    class Config:
        from_attributes = True
