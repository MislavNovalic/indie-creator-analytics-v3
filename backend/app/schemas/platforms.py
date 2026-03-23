from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from uuid import UUID


class PlatformConnectionResponse(BaseModel):
    id: UUID
    platform: str
    status: str
    connected_at: str
    stats: Dict[str, Any]

    class Config:
        from_attributes = True


class PlatformMetricPoint(BaseModel):
    date: str
    data: Dict[str, Any]


class PlatformMetricsResponse(BaseModel):
    platform: str
    days: int
    metrics: List[PlatformMetricPoint]


class ResonanceTheme(BaseModel):
    theme: str
    scores: Dict[str, float]   # platform -> score 0-100
    description: str


class ResonanceMapResponse(BaseModel):
    platforms: List[str]
    themes: List[ResonanceTheme]
    insight: str
