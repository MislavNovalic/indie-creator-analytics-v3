import csv
import io
import math
import statistics
from datetime import date, timedelta
from uuid import UUID
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..models.channel import Channel, Video
from ..models.metrics import ChannelMetric, VideoMetric
from ..core.deps import get_current_user
from ..schemas.analytics import (
    MomentumResponse, MomentumScore, VideoBreakout,
    DecayResponse, VideoDecayCurve, DecayPoint,
    ComparisonResponse, ChannelComparisonData,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _compute_momentum(channel: Channel, db: Session) -> MomentumScore:
    since_90 = date.today() - timedelta(days=90)
    metrics_90 = (
        db.query(ChannelMetric)
        .filter(ChannelMetric.channel_id == channel.id, ChannelMetric.snapshot_date >= since_90)
        .order_by(ChannelMetric.snapshot_date.asc())
        .all()
    )

    if len(metrics_90) < 14:
        return MomentumScore(
            score=50, velocity_score=20, ctr_score=15, watch_time_score=15,
            label="Insufficient Data", trend="stable",
        )

    recent_7 = metrics_90[-7:]
    prev_7 = metrics_90[-14:-7]

    # --- Velocity score (0-40): 7-day sub growth vs 90-day average daily growth ---
    sub_growth_7 = (recent_7[-1].subscribers - recent_7[0].subscribers) / max(recent_7[0].subscribers, 1)
    sub_growth_90 = (metrics_90[-1].subscribers - metrics_90[0].subscribers) / max(metrics_90[0].subscribers, 1)
    avg_daily_90 = sub_growth_90 / 90
    avg_daily_7 = sub_growth_7 / 7
    velocity_ratio = avg_daily_7 / max(avg_daily_90, 0.00001)
    velocity_score = min(40.0, max(0.0, 20.0 * velocity_ratio))

    # --- CTR score (0-30): recent 7-day avg CTR vs 90-day avg CTR ---
    ctrs_90 = [m.ctr for m in metrics_90 if m.ctr > 0]
    avg_ctr_90 = statistics.mean(ctrs_90) if ctrs_90 else 0.05
    ctrs_7 = [m.ctr for m in recent_7 if m.ctr > 0]
    avg_ctr_7 = statistics.mean(ctrs_7) if ctrs_7 else avg_ctr_90
    ctr_ratio = avg_ctr_7 / max(avg_ctr_90, 0.001)
    ctr_score = min(30.0, max(0.0, 15.0 * ctr_ratio))

    # --- Watch time score (0-30): watch time per view recent vs historical ---
    def wt_per_view(rows):
        vals = [m.watch_time_hrs / max(m.daily_views, 1) for m in rows if m.daily_views > 0]
        return statistics.mean(vals) if vals else 0.07

    wt_ratio = wt_per_view(recent_7) / max(wt_per_view(metrics_90), 0.0001)
    wt_score = min(30.0, max(0.0, 15.0 * wt_ratio))

    total = velocity_score + ctr_score + wt_score

    # Trend from views week-over-week
    prev_views = sum(m.daily_views for m in prev_7) / max(len(prev_7), 1)
    curr_views = sum(m.daily_views for m in recent_7) / max(len(recent_7), 1)
    if curr_views > prev_views * 1.05:
        trend = "up"
    elif curr_views < prev_views * 0.95:
        trend = "down"
    else:
        trend = "stable"

    if total >= 75:
        label = "Peak Momentum"
    elif total >= 55:
        label = "Momentum Building"
    elif total >= 35:
        label = "Steady Growth"
    elif total >= 20:
        label = "Cooling Down"
    else:
        label = "Needs Attention"

    return MomentumScore(
        score=round(total, 1),
        velocity_score=round(velocity_score, 1),
        ctr_score=round(ctr_score, 1),
        watch_time_score=round(wt_score, 1),
        label=label,
        trend=trend,
    )


@router.get("/momentum/{channel_id}", response_model=MomentumResponse)
def get_momentum(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id, Channel.user_id == current_user.id
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    momentum = _compute_momentum(channel, db)

    # Breakout detection: videos with recent daily avg > 2× channel median
    videos = db.query(Video).filter(Video.channel_id == channel_id).all()
    channel_median_daily = channel.total_views / max(channel.video_count, 1) / 30

    breakouts: List[VideoBreakout] = []
    for video in videos:
        since = date.today() - timedelta(days=14)
        recent_vms = (
            db.query(VideoMetric)
            .filter(VideoMetric.video_id == video.id, VideoMetric.snapshot_date >= since)
            .order_by(VideoMetric.snapshot_date.asc())
            .all()
        )
        if not recent_vms:
            continue
        avg_recent = sum(m.views for m in recent_vms[-7:]) / max(len(recent_vms[-7:]), 1)
        ratio = avg_recent / max(channel_median_daily, 1)
        if ratio < 1.8:
            continue

        if video.published_at:
            pub_date = video.published_at.date() if hasattr(video.published_at, "date") else video.published_at
            age = (date.today() - pub_date).days
            btype = "viral" if age <= 14 else ("evergreen" if age > 60 else "spike")
        else:
            btype = "spike"

        breakouts.append(VideoBreakout(
            video_id=str(video.id),
            title=video.title,
            breakout_type=btype,
            performance_ratio=round(ratio, 2),
            published_at=str(video.published_at.date()) if video.published_at else None,
            views=video.views,
        ))

    breakouts.sort(key=lambda x: x.performance_ratio, reverse=True)
    return MomentumResponse(
        channel_id=channel.id,
        channel_name=channel.name,
        momentum=momentum,
        breakout_videos=breakouts[:6],
    )


@router.get("/decay/{channel_id}", response_model=DecayResponse)
def get_decay_curves(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id, Channel.user_id == current_user.id
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    videos = (
        db.query(Video)
        .filter(Video.channel_id == channel_id)
        .order_by(Video.views.desc())
        .limit(8)
        .all()
    )
    curves: List[VideoDecayCurve] = []

    for video in videos:
        vms = (
            db.query(VideoMetric)
            .filter(VideoMetric.video_id == video.id)
            .order_by(VideoMetric.snapshot_date.asc())
            .all()
        )
        if len(vms) < 5:
            continue

        views_list = [m.views for m in vms]
        peak = max(views_list)
        if peak == 0:
            continue

        peak_idx = views_list.index(peak)
        post_peak = views_list[peak_idx:]
        if len(post_peak) < 3:
            continue

        # Log-based decay coefficient
        decay_vals = []
        for i in range(1, min(len(post_peak), 20)):
            if post_peak[i] > 0 and post_peak[i - 1] > 0:
                decay_vals.append(math.log(post_peak[i - 1] / post_peak[i]))
        avg_decay = statistics.mean(decay_vals) if decay_vals else 0.1

        if avg_decay > 0.18:
            decay_type = "spike"
        elif avg_decay > 0.07:
            decay_type = "steady"
        else:
            decay_type = "evergreen"

        curve = [
            DecayPoint(day=i, views=v, normalized=round(v / peak, 4))
            for i, v in enumerate(views_list[:30])
        ]
        curves.append(VideoDecayCurve(
            video_id=str(video.id),
            title=video.title,
            decay_type=decay_type,
            decay_coefficient=round(avg_decay, 4),
            peak_views=peak,
            curve=curve,
        ))

    return DecayResponse(channel_id=channel.id, channel_name=channel.name, curves=curves)


@router.get("/compare", response_model=ComparisonResponse)
def compare_channels(
    channel_ids: str = Query(..., description="Comma-separated channel UUIDs (max 4)"),
    metric: str = Query(default="subscribers"),
    days: int = Query(default=30, ge=7, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    valid_metrics = {"subscribers", "daily_views", "watch_time_hrs", "impressions", "ctr"}
    if metric not in valid_metrics:
        raise HTTPException(status_code=400, detail=f"metric must be one of {valid_metrics}")

    ids = [uid.strip() for uid in channel_ids.split(",") if uid.strip()][:4]
    since = date.today() - timedelta(days=days)

    result_channels: List[ChannelComparisonData] = []
    shared_dates: List[str] = []

    for cid in ids:
        try:
            ch_uuid = UUID(cid)
        except ValueError:
            continue
        channel = db.query(Channel).filter(
            Channel.id == ch_uuid, Channel.user_id == current_user.id
        ).first()
        if not channel:
            continue
        rows = (
            db.query(ChannelMetric)
            .filter(ChannelMetric.channel_id == ch_uuid, ChannelMetric.snapshot_date >= since)
            .order_by(ChannelMetric.snapshot_date.asc())
            .all()
        )
        dates = [str(r.snapshot_date) for r in rows]
        data = [float(getattr(r, metric)) for r in rows]

        if not shared_dates:
            shared_dates = dates

        result_channels.append(ChannelComparisonData(
            id=str(channel.id),
            name=channel.name,
            color=channel.color,
            data=data,
        ))

    return ComparisonResponse(metric=metric, dates=shared_dates, channels=result_channels)


@router.get("/export/{channel_id}")
def export_csv(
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

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["date", "subscribers", "daily_views", "watch_time_hrs", "impressions", "ctr"])
    for r in rows:
        writer.writerow([
            r.snapshot_date, r.subscribers, r.daily_views,
            round(r.watch_time_hrs, 1), r.impressions, round(r.ctr, 4),
        ])

    output.seek(0)
    filename = f"{channel.name.replace(' ', '_')}_metrics_{days}d.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
