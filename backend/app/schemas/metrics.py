from pydantic import BaseModel
from datetime import date
from uuid import UUID
from typing import List


class MetricPoint(BaseModel):
    date: str
    subscribers: int
    daily_views: int
    watch_time_hrs: float
    impressions: int
    ctr: float


class ChannelMetricsResponse(BaseModel):
    channel_id: UUID
    channel_name: str
    days: int
    data: List[MetricPoint]


class VideoMetricPoint(BaseModel):
    date: str
    views: int
    likes: int
    comments: int


class VideoMetricsResponse(BaseModel):
    video_id: UUID
    video_title: str
    data: List[VideoMetricPoint]
