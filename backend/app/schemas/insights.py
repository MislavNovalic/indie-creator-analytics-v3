from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID


class GoalCreate(BaseModel):
    label: str
    metric: str
    target_value: float
    current_value: float = 0
    color: str = "#6366f1"
    channel_id: Optional[str] = None


class GoalUpdate(BaseModel):
    label: Optional[str] = None
    target_value: Optional[float] = None
    current_value: Optional[float] = None
    color: Optional[str] = None
    is_completed: Optional[bool] = None


class GoalResponse(BaseModel):
    id: UUID
    label: str
    metric: str
    target_value: float
    current_value: float
    color: str
    eta: Optional[str]
    is_completed: bool
    channel_id: Optional[UUID]

    class Config:
        from_attributes = True


class AnomalyItem(BaseModel):
    type: str          # "surge" | "drop" | "ctr_drop" | "milestone"
    severity: str      # "info" | "warning" | "critical"
    title: str
    description: str
    metric: str
    change_pct: float


class AnomalyResponse(BaseModel):
    channel_id: UUID
    channel_name: str
    anomalies: List[AnomalyItem]


class ContentGap(BaseModel):
    topic: str
    reasoning: str
    estimated_demand: str   # "High" | "Medium" | "Niche"
    related_to: str         # existing video title it's adjacent to


class ContentGapsResponse(BaseModel):
    channel_id: UUID
    gaps: List[ContentGap]
    generated_by: str   # "claude" | "heuristic"


class WeeklyBriefResponse(BaseModel):
    channel_id: UUID
    channel_name: str
    brief: str          # narrative text from Claude
    generated_by: str   # "claude" | "heuristic"
    period: str
