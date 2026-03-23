import random
from datetime import date, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..models.channel import Channel
from ..models.platform import PlatformConnection, PlatformMetric
from ..core.deps import get_current_user
from ..schemas.platforms import (
    PlatformConnectionResponse, PlatformMetricsResponse,
    PlatformMetricPoint, ResonanceMapResponse, ResonanceTheme,
)

router = APIRouter(prefix="/platforms", tags=["platforms"])

SUPPORTED_PLATFORMS = ["twitch", "substack", "spotify"]

# Resonance scores by channel category × theme
# Rows: theme, Cols: category → {platform: score}
RESONANCE_BASE = {
    "Tutorial & Educational": {
        "Technology":  {"youtube": 92, "twitch": 60, "substack": 78, "spotify": 55},
        "Design":      {"youtube": 88, "twitch": 50, "substack": 80, "spotify": 45},
        "Gaming":      {"youtube": 72, "twitch": 58, "substack": 40, "spotify": 35},
    },
    "Live & Interactive": {
        "Technology":  {"youtube": 45, "twitch": 91, "substack": 22, "spotify": 15},
        "Design":      {"youtube": 38, "twitch": 82, "substack": 28, "spotify": 20},
        "Gaming":      {"youtube": 55, "twitch": 97, "substack": 18, "spotify": 12},
    },
    "Long-Form Analysis": {
        "Technology":  {"youtube": 70, "twitch": 28, "substack": 88, "spotify": 82},
        "Design":      {"youtube": 65, "twitch": 22, "substack": 85, "spotify": 75},
        "Gaming":      {"youtube": 60, "twitch": 35, "substack": 48, "spotify": 62},
    },
    "Quick Entertainment": {
        "Technology":  {"youtube": 58, "twitch": 75, "substack": 20, "spotify": 30},
        "Design":      {"youtube": 62, "twitch": 68, "substack": 25, "spotify": 22},
        "Gaming":      {"youtube": 80, "twitch": 88, "substack": 15, "spotify": 28},
    },
    "Community & Events": {
        "Technology":  {"youtube": 55, "twitch": 70, "substack": 65, "spotify": 42},
        "Design":      {"youtube": 60, "twitch": 62, "substack": 70, "spotify": 38},
        "Gaming":      {"youtube": 72, "twitch": 85, "substack": 45, "spotify": 35},
    },
}

THEME_DESCRIPTIONS = {
    "Tutorial & Educational": "Step-by-step guides, walkthroughs, how-to content.",
    "Live & Interactive": "Real-time streams, Q&A, live coding or gaming sessions.",
    "Long-Form Analysis": "Deep dives, essays, podcast-style breakdowns.",
    "Quick Entertainment": "Clips, shorts, viral moments, reaction content.",
    "Community & Events": "Collabs, challenges, milestones, community spotlights.",
}


def _seed_platform_data(connection: PlatformConnection, db: Session) -> None:
    """Generate 90 days of realistic mock metrics for a newly connected platform."""
    rng = random.Random(str(connection.id))
    platform = connection.platform

    for i in range(90):
        snap = date.today() - timedelta(days=89 - i)
        if platform == "twitch":
            followers = int(connection.stats.get("followers", 12000)) - rng.randint(0, 50) + i * rng.randint(5, 25)
            data = {
                "followers": max(0, followers),
                "avg_viewers": rng.randint(120, 480),
                "peak_viewers": rng.randint(300, 1200),
                "stream_minutes": rng.randint(0, 180),
                "clips_views": rng.randint(200, 4000),
            }
        elif platform == "substack":
            subs = int(connection.stats.get("subscribers", 5400)) - rng.randint(0, 30) + i * rng.randint(2, 18)
            data = {
                "subscribers": max(0, subs),
                "open_rate": round(rng.uniform(0.38, 0.62), 3),
                "paid_subscribers": int(subs * rng.uniform(0.08, 0.14)),
                "posts_published": 1 if rng.random() < 0.15 else 0,
            }
        else:  # spotify
            streams = int(connection.stats.get("total_streams", 0)) + i * rng.randint(80, 500)
            data = {
                "streams": rng.randint(200, 2800),
                "monthly_listeners": rng.randint(800, 5000),
                "followers": int(connection.stats.get("followers", 2200)) + i * rng.randint(1, 8),
                "episodes_published": 1 if rng.random() < 0.12 else 0,
            }

        db.add(PlatformMetric(
            connection_id=connection.id,
            snapshot_date=snap,
            data=data,
        ))


@router.get("", response_model=list[PlatformConnectionResponse])
def list_platforms(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conns = (
        db.query(PlatformConnection)
        .filter(PlatformConnection.user_id == current_user.id, PlatformConnection.status == "connected")
        .all()
    )
    return [
        PlatformConnectionResponse(
            id=c.id,
            platform=c.platform,
            status=c.status,
            connected_at=str(c.connected_at),
            stats=c.stats or {},
        )
        for c in conns
    ]


@router.post("/{platform}/connect", response_model=PlatformConnectionResponse)
def connect_platform(
    platform: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if platform not in SUPPORTED_PLATFORMS:
        raise HTTPException(status_code=400, detail=f"Unsupported platform: {platform}")

    existing = db.query(PlatformConnection).filter(
        PlatformConnection.user_id == current_user.id,
        PlatformConnection.platform == platform,
    ).first()
    if existing and existing.status == "connected":
        raise HTTPException(status_code=409, detail="Already connected")

    # Generate realistic aggregate stats
    rng = random.Random(str(current_user.id) + platform)
    if platform == "twitch":
        stats = {
            "username": f"{current_user.display_name or 'creator'}TV",
            "followers": rng.randint(8000, 35000),
            "avg_viewers": rng.randint(150, 600),
            "peak_viewers": rng.randint(400, 2500),
            "total_stream_hours": rng.randint(120, 800),
            "clips_views": rng.randint(15000, 120000),
            "subscriber_count": rng.randint(50, 400),
        }
    elif platform == "substack":
        stats = {
            "publication": f"{current_user.display_name or 'Creator'} Notes",
            "subscribers": rng.randint(3000, 18000),
            "open_rate": round(rng.uniform(0.40, 0.62), 3),
            "paid_subscribers": rng.randint(100, 800),
            "paid_ratio": round(rng.uniform(0.05, 0.14), 3),
            "posts_published": rng.randint(12, 80),
        }
    else:  # spotify
        stats = {
            "show_name": f"{current_user.display_name or 'Creator'} Podcast",
            "total_streams": rng.randint(20000, 180000),
            "monthly_listeners": rng.randint(1500, 12000),
            "followers": rng.randint(800, 6000),
            "episodes_count": rng.randint(8, 60),
            "avg_episode_streams": rng.randint(400, 3500),
        }

    if existing:
        existing.status = "connected"
        existing.stats = stats
        existing.connected_at = datetime.utcnow()
        conn = existing
    else:
        conn = PlatformConnection(
            user_id=current_user.id,
            platform=platform,
            status="connected",
            stats=stats,
        )
        db.add(conn)
        db.flush()

    _seed_platform_data(conn, db)
    db.commit()
    db.refresh(conn)

    return PlatformConnectionResponse(
        id=conn.id,
        platform=conn.platform,
        status=conn.status,
        connected_at=str(conn.connected_at),
        stats=conn.stats or {},
    )


@router.delete("/{platform}/disconnect")
def disconnect_platform(
    platform: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conn = db.query(PlatformConnection).filter(
        PlatformConnection.user_id == current_user.id,
        PlatformConnection.platform == platform,
    ).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Platform not connected")
    conn.status = "disconnected"
    db.commit()
    return {"detail": f"{platform} disconnected"}


@router.get("/{platform}/metrics", response_model=PlatformMetricsResponse)
def get_platform_metrics(
    platform: str,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conn = db.query(PlatformConnection).filter(
        PlatformConnection.user_id == current_user.id,
        PlatformConnection.platform == platform,
        PlatformConnection.status == "connected",
    ).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Platform not connected")

    since = date.today() - timedelta(days=days)
    rows = (
        db.query(PlatformMetric)
        .filter(PlatformMetric.connection_id == conn.id, PlatformMetric.snapshot_date >= since)
        .order_by(PlatformMetric.snapshot_date.asc())
        .all()
    )

    return PlatformMetricsResponse(
        platform=platform,
        days=days,
        metrics=[PlatformMetricPoint(date=str(r.snapshot_date), data=r.data) for r in rows],
    )


@router.get("/resonance/map", response_model=ResonanceMapResponse)
def get_resonance_map(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    connected = (
        db.query(PlatformConnection)
        .filter(PlatformConnection.user_id == current_user.id, PlatformConnection.status == "connected")
        .all()
    )
    connected_platforms = [c.platform for c in connected]
    all_platforms = ["youtube"] + [p for p in ["twitch", "substack", "spotify"] if p in connected_platforms]

    # Determine dominant category from user's channels
    channels = db.query(Channel).filter(Channel.user_id == current_user.id).all()
    category_counts: dict = {}
    for ch in channels:
        if ch.category:
            category_counts[ch.category] = category_counts.get(ch.category, 0) + 1
    dominant_category = max(category_counts, key=category_counts.get) if category_counts else "Technology"

    themes = []
    for theme_name, cat_map in RESONANCE_BASE.items():
        scores_for_cat = cat_map.get(dominant_category, cat_map.get("Technology", {}))
        # Only include connected platforms + youtube
        filtered = {p: scores_for_cat[p] for p in all_platforms if p in scores_for_cat}
        themes.append(ResonanceTheme(
            theme=theme_name,
            scores=filtered,
            description=THEME_DESCRIPTIONS[theme_name],
        ))

    best_theme = max(themes, key=lambda t: sum(t.scores.values()) / max(len(t.scores), 1))
    best_platform = max(best_theme.scores, key=best_theme.scores.get) if best_theme.scores else "youtube"

    insight = (
        f"Your strongest resonance is in \"{best_theme.theme}\" content — "
        f"especially on {best_platform.title()}. "
        f"Expanding {best_theme.theme.lower()} formats across all connected platforms "
        f"could unlock your highest cross-audience growth."
    )

    return ResonanceMapResponse(platforms=all_platforms, themes=themes, insight=insight)
