from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID


class MomentumScore(BaseModel):
    score: float
    velocity_score: float
    ctr_score: float
    watch_time_score: float
    label: str
    trend: str  # "up" | "down" | "stable"


class VideoBreakout(BaseModel):
    video_id: str
    title: str
    breakout_type: str  # "viral" | "spike" | "evergreen"
    performance_ratio: float
    published_at: Optional[str]
    views: int


class MomentumResponse(BaseModel):
    channel_id: UUID
    channel_name: str
    momentum: MomentumScore
    breakout_videos: List[VideoBreakout]


class DecayPoint(BaseModel):
    day: int
    views: int
    normalized: float


class VideoDecayCurve(BaseModel):
    video_id: str
    title: str
    decay_type: str  # "spike" | "steady" | "evergreen"
    decay_coefficient: float
    peak_views: int
    curve: List[DecayPoint]


class DecayResponse(BaseModel):
    channel_id: UUID
    channel_name: str
    curves: List[VideoDecayCurve]


class ChannelComparisonData(BaseModel):
    id: str
    name: str
    color: str
    data: List[float]


class ComparisonResponse(BaseModel):
    metric: str
    dates: List[str]
    channels: List[ChannelComparisonData]
