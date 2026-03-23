from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.channel import Channel, Video
from ..models.metrics import ChannelMetric, VideoMetric
from ..schemas.metrics import ChannelMetricsResponse, MetricPoint, VideoMetricsResponse, VideoMetricPoint
from ..core.deps import get_current_user
from datetime import date, timedelta

router = APIRouter(tags=["metrics"])


@router.get("/channels/{channel_id}/metrics", response_model=ChannelMetricsResponse)
def channel_metrics(
    channel_id: UUID,
    days: int = Query(default=30, ge=7, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id, Channel.user_id == current_user.id
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    since = date.today() - timedelta(days=days)
    rows = (
        db.query(ChannelMetric)
        .filter(ChannelMetric.channel_id == channel_id, ChannelMetric.snapshot_date >= since)
        .order_by(ChannelMetric.snapshot_date.asc())
        .all()
    )

    data = [
        MetricPoint(
            date=str(r.snapshot_date),
            subscribers=r.subscribers,
            daily_views=r.daily_views,
            watch_time_hrs=round(r.watch_time_hrs, 1),
            impressions=r.impressions,
            ctr=round(r.ctr, 4),
        )
        for r in rows
    ]

    return ChannelMetricsResponse(
        channel_id=channel.id,
        channel_name=channel.name,
        days=days,
        data=data,
    )


@router.get("/videos/{video_id}/metrics", response_model=VideoMetricsResponse)
def video_metrics(
    video_id: UUID,
    days: int = Query(default=30, ge=7, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = db.query(Video).join(Channel).filter(
        Video.id == video_id, Channel.user_id == current_user.id
    ).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    since = date.today() - timedelta(days=days)
    rows = (
        db.query(VideoMetric)
        .filter(VideoMetric.video_id == video_id, VideoMetric.snapshot_date >= since)
        .order_by(VideoMetric.snapshot_date.asc())
        .all()
    )

    data = [
        VideoMetricPoint(
            date=str(r.snapshot_date),
            views=r.views,
            likes=r.likes,
            comments=r.comments,
        )
        for r in rows
    ]

    return VideoMetricsResponse(video_id=video.id, video_title=video.title, data=data)
