import statistics
from datetime import date, timedelta
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..models.channel import Channel, Video
from ..models.metrics import ChannelMetric, VideoMetric
from ..models.insights import Goal
from ..core.deps import get_current_user
from ..schemas.insights import (
    GoalCreate, GoalUpdate, GoalResponse,
    AnomalyItem, AnomalyResponse,
    ContentGap, ContentGapsResponse,
    WeeklyBriefResponse,
)
from ..config import settings

router = APIRouter(prefix="/insights", tags=["insights"])


# ── Anomaly detection (rule-based) ──────────────────────────────────────────

def _detect_anomalies(channel: Channel, db: Session) -> list[AnomalyItem]:
    today = date.today()
    recent = (
        db.query(ChannelMetric)
        .filter(ChannelMetric.channel_id == channel.id, ChannelMetric.snapshot_date >= today - timedelta(days=14))
        .order_by(ChannelMetric.snapshot_date.asc())
        .all()
    )
    if len(recent) < 8:
        return []

    curr_7 = recent[-7:]
    prev_7 = recent[-14:-7]

    def avg(rows, field):
        vals = [getattr(r, field) for r in rows]
        return statistics.mean(vals) if vals else 0

    anomalies: list[AnomalyItem] = []

    # Views change
    curr_views = avg(curr_7, "daily_views")
    prev_views = avg(prev_7, "daily_views")
    if prev_views > 0:
        pct = (curr_views - prev_views) / prev_views * 100
        if pct >= 40:
            anomalies.append(AnomalyItem(
                type="surge", severity="info", metric="daily_views",
                title="Views Surge Detected",
                description=f"Daily views are up {pct:.0f}% compared to the previous 7 days. Something is driving significant new traffic.",
                change_pct=round(pct, 1),
            ))
        elif pct <= -25:
            anomalies.append(AnomalyItem(
                type="drop", severity="warning", metric="daily_views",
                title="Views Drop Alert",
                description=f"Daily views fell {abs(pct):.0f}% week-over-week. This may indicate audience fatigue or algorithm changes.",
                change_pct=round(pct, 1),
            ))

    # CTR change
    curr_ctr = avg(curr_7, "ctr")
    prev_ctr = avg(prev_7, "ctr")
    if prev_ctr > 0:
        ctr_pct = (curr_ctr - prev_ctr) / prev_ctr * 100
        if ctr_pct <= -20:
            anomalies.append(AnomalyItem(
                type="ctr_drop", severity="warning", metric="ctr",
                title="Click-Through Rate Declining",
                description=f"CTR dropped {abs(ctr_pct):.0f}% this week. Consider refreshing thumbnails or titles to improve impressions-to-click ratio.",
                change_pct=round(ctr_pct, 1),
            ))
        elif ctr_pct >= 25:
            anomalies.append(AnomalyItem(
                type="surge", severity="info", metric="ctr",
                title="CTR Spike",
                description=f"Click-through rate is up {ctr_pct:.0f}%! Your recent thumbnails and titles are resonating strongly with new viewers.",
                change_pct=round(ctr_pct, 1),
            ))

    # Subscriber surge
    curr_subs = avg(curr_7, "subscribers")
    prev_subs = avg(prev_7, "subscribers")
    if prev_subs > 0:
        sub_pct = (curr_subs - prev_subs) / prev_subs * 100
        if sub_pct >= 30:
            anomalies.append(AnomalyItem(
                type="surge", severity="info", metric="subscribers",
                title="Subscriber Surge",
                description=f"Subscriber count grew {sub_pct:.0f}% faster than usual this week. Check which video or collaboration drove the spike.",
                change_pct=round(sub_pct, 1),
            ))

    return anomalies


@router.get("/anomalies/{channel_id}", response_model=AnomalyResponse)
def get_anomalies(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id, Channel.user_id == current_user.id
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    anomalies = _detect_anomalies(channel, db)
    return AnomalyResponse(channel_id=channel.id, channel_name=channel.name, anomalies=anomalies)


# ── Weekly Brief (Claude or heuristic fallback) ──────────────────────────────

def _heuristic_brief(channel: Channel, db: Session, period: str) -> str:
    today = date.today()
    rows = (
        db.query(ChannelMetric)
        .filter(ChannelMetric.channel_id == channel.id, ChannelMetric.snapshot_date >= today - timedelta(days=14))
        .order_by(ChannelMetric.snapshot_date.asc())
        .all()
    )
    if not rows:
        return "Not enough data to generate a brief yet."

    curr = rows[-7:]
    prev = rows[-14:-7] if len(rows) >= 14 else rows[:7]

    curr_views = sum(r.daily_views for r in curr)
    prev_views = sum(r.daily_views for r in prev)
    sub_delta = curr[-1].subscribers - curr[0].subscribers if curr else 0
    avg_ctr = round(statistics.mean([r.ctr for r in curr if r.ctr]) * 100, 2) if curr else 0

    trend = "up" if curr_views > prev_views * 1.05 else ("down" if curr_views < prev_views * 0.95 else "steady")
    emoji = "📈" if trend == "up" else ("📉" if trend == "down" else "➡️")

    return (
        f"**Weekly Performance Brief — {period}**\n\n"
        f"{emoji} **{channel.name}** had a {trend} week. "
        f"Total views reached **{curr_views:,}**, "
        f"{'up' if curr_views >= prev_views else 'down'} from {prev_views:,} the week prior. "
        f"You gained **{sub_delta:+,} subscribers** over the last 7 days, "
        f"with an average CTR of **{avg_ctr}%**.\n\n"
        f"To generate a richer AI-written narrative, add your ANTHROPIC_API_KEY to the backend environment."
    )


@router.post("/brief/{channel_id}", response_model=WeeklyBriefResponse)
async def generate_brief(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id, Channel.user_id == current_user.id
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    today = date.today()
    period = f"{(today - timedelta(days=7)).strftime('%b %d')} – {today.strftime('%b %d, %Y')}"

    api_key = getattr(settings, "ANTHROPIC_API_KEY", None)
    if not api_key or api_key == "":
        brief = _heuristic_brief(channel, db, period)
        return WeeklyBriefResponse(
            channel_id=channel.id, channel_name=channel.name,
            brief=brief, generated_by="heuristic", period=period,
        )

    # Gather context for Claude
    rows_14 = (
        db.query(ChannelMetric)
        .filter(ChannelMetric.channel_id == channel.id, ChannelMetric.snapshot_date >= today - timedelta(days=14))
        .order_by(ChannelMetric.snapshot_date.asc())
        .all()
    )
    curr_7 = rows_14[-7:]
    prev_7 = rows_14[-14:-7] if len(rows_14) >= 14 else rows_14[:7]

    curr_views = sum(r.daily_views for r in curr_7)
    prev_views = sum(r.daily_views for r in prev_7)
    sub_delta = (curr_7[-1].subscribers - curr_7[0].subscribers) if curr_7 else 0
    avg_ctr = round(statistics.mean([r.ctr for r in curr_7 if r.ctr]) * 100, 2) if curr_7 else 0

    top_videos = (
        db.query(Video)
        .filter(Video.channel_id == channel_id)
        .order_by(Video.views.desc())
        .limit(5)
        .all()
    )
    video_list = "\n".join(f"- {v.title} ({v.views:,} views)" for v in top_videos)
    anomalies = _detect_anomalies(channel, db)
    anomaly_text = "\n".join(f"- {a.title}: {a.description}" for a in anomalies) or "No anomalies detected."

    prompt = (
        f"You are a thoughtful analytics advisor for indie content creators. "
        f"Write a warm, narrative-style weekly performance brief (around 250 words) "
        f"for the creator behind the channel \"{channel.name}\" ({channel.category or 'creator'} content).\n\n"
        f"DATA FOR THE WEEK OF {period}:\n"
        f"- Total views this week: {curr_views:,} (prev week: {prev_views:,})\n"
        f"- Net subscriber change: {sub_delta:+,}\n"
        f"- Average CTR: {avg_ctr}%\n"
        f"- Total subscribers: {channel.subscriber_count:,}\n\n"
        f"TOP VIDEOS ALL TIME:\n{video_list}\n\n"
        f"ANOMALIES THIS WEEK:\n{anomaly_text}\n\n"
        f"Write the brief in second person ('You', 'Your channel'). "
        f"Be specific, insightful, and end with one actionable recommendation. "
        f"Do NOT use bullet points — write flowing paragraphs. "
        f"Do NOT include any headers or markdown formatting — plain text only."
    )

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        brief = message.content[0].text
        generated_by = "claude"
    except Exception:
        brief = _heuristic_brief(channel, db, period)
        generated_by = "heuristic"

    return WeeklyBriefResponse(
        channel_id=channel.id, channel_name=channel.name,
        brief=brief, generated_by=generated_by, period=period,
    )


# ── Content Gap Analysis ──────────────────────────────────────────────────────

def _heuristic_gaps(channel: Channel) -> list[ContentGap]:
    """Rule-based content gap suggestions by category."""
    gaps_by_category = {
        "Technology": [
            ContentGap(topic="Building a SaaS from Scratch", reasoning="Your audience loves project-based tutorials but no end-to-end SaaS series exists yet.", estimated_demand="High", related_to="Full Stack Project: Vue + FastAPI + Postgres"),
            ContentGap(topic="System Design Basics for Indie Devs", reasoning="System design is a hot topic adjacent to your backend content but missing from your catalog.", estimated_demand="High", related_to="How I Structure My FastAPI Projects"),
            ContentGap(topic="Monetizing Open-Source Projects", reasoning="Creators in your niche are increasingly interested in the business side of development.", estimated_demand="Medium", related_to="CI/CD Pipeline with GitHub Actions"),
            ContentGap(topic="AI API Integration Tutorial", reasoning="LLM integration is the fastest-growing adjacent topic to full-stack development right now.", estimated_demand="High", related_to="Building a Real-Time Dashboard with WebSockets"),
            ContentGap(topic="Debugging Production Incidents Live", reasoning="Authentic, live debugging sessions perform well but are rare in tutorial channels.", estimated_demand="Niche", related_to="PostgreSQL Performance Tips You Need to Know"),
        ],
        "Design": [
            ContentGap(topic="Designing for AI Interfaces", reasoning="AI products need new UX patterns your audience is eager to learn about.", estimated_demand="High", related_to="UX Case Study: Redesigning a Banking App"),
            ContentGap(topic="Design-to-Code Handoff in 2025", reasoning="The gap between designers and developers is a perennial pain point with no definitive guide.", estimated_demand="High", related_to="Component Library in Figma — From Scratch"),
            ContentGap(topic="Emotional Design & Delight", reasoning="Micro-interaction content performs well for you — deeper emotional design theory would resonate.", estimated_demand="Medium", related_to="Micro-interactions That Delight Users"),
            ContentGap(topic="Figma to Framer: Motion Design", reasoning="Motion/interaction is the next frontier for designers, barely covered in your catalog.", estimated_demand="High", related_to="Prototyping Advanced Animations in Figma"),
            ContentGap(topic="SaaS Onboarding UX Teardown", reasoning="Product teardown content builds authority and drives search traffic from founders.", estimated_demand="Medium", related_to="Designing Empty States That Convert"),
        ],
        "Gaming": [
            ContentGap(topic="Launch Week Postmortem", reasoning="Authentic launch debriefs perform extremely well but are absent from your current catalog.", estimated_demand="High", related_to="I Released My First Steam Game!"),
            ContentGap(topic="Porting Your Game to Mobile", reasoning="Mobile porting is highly searched and adjacent to your Unity/Godot content.", estimated_demand="High", related_to="Unity vs Godot in 2025 — My Honest Take"),
            ContentGap(topic="Monetization Deep-Dive for Indie Games", reasoning="Revenue strategy content is rare but high-value for your developer audience.", estimated_demand="High", related_to="How to Market Your Indie Game on Zero Budget"),
            ContentGap(topic="Building a Pixel Art Style Guide", reasoning="Art direction for small teams is underserved — connects your art + dev audience.", estimated_demand="Medium", related_to="Pixel Art Animation for Your Game"),
            ContentGap(topic="Game Design Document from Scratch", reasoning="Pre-production planning content is constantly searched but rarely covered in devlog channels.", estimated_demand="High", related_to="I Made a Game in 72 Hours — GMTK Game Jam"),
        ],
    }
    category = channel.category or "Technology"
    return gaps_by_category.get(category, gaps_by_category["Technology"])


@router.get("/content-gaps/{channel_id}", response_model=ContentGapsResponse)
async def get_content_gaps(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id, Channel.user_id == current_user.id
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    api_key = getattr(settings, "ANTHROPIC_API_KEY", None)
    if not api_key or api_key == "":
        return ContentGapsResponse(
            channel_id=channel.id,
            gaps=_heuristic_gaps(channel),
            generated_by="heuristic",
        )

    videos = (
        db.query(Video)
        .filter(Video.channel_id == channel_id)
        .order_by(Video.views.desc())
        .limit(20)
        .all()
    )
    video_titles = "\n".join(f"- {v.title}" for v in videos)
    prompt = (
        f"You are a content strategy advisor for indie creators. "
        f"The creator runs a {channel.category or 'content'} channel called \"{channel.name}\".\n\n"
        f"Their existing video catalog (top 20 by views):\n{video_titles}\n\n"
        f"Identify exactly 5 content gap topics they haven't covered yet but their audience is likely craving. "
        f"For each topic respond in this exact JSON array format (no markdown, pure JSON):\n"
        f'[{{"topic": "...", "reasoning": "...", "estimated_demand": "High|Medium|Niche", "related_to": "..."}}]'
    )

    try:
        import anthropic
        import json as _json
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = message.content[0].text.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        parsed = _json.loads(raw.strip())
        gaps = [ContentGap(**item) for item in parsed[:5]]
        generated_by = "claude"
    except Exception:
        gaps = _heuristic_gaps(channel)
        generated_by = "heuristic"

    return ContentGapsResponse(channel_id=channel.id, gaps=gaps, generated_by=generated_by)


# ── Goal CRUD ────────────────────────────────────────────────────────────────

def _compute_eta(goal: Goal, db: Session) -> Optional[str]:
    """Estimate completion date from recent growth velocity."""
    if not goal.channel_id or goal.current_value >= goal.target_value:
        return None
    channel = db.query(Channel).filter(Channel.id == goal.channel_id).first()
    if not channel:
        return None

    today = date.today()
    rows = (
        db.query(ChannelMetric)
        .filter(ChannelMetric.channel_id == goal.channel_id, ChannelMetric.snapshot_date >= today - timedelta(days=30))
        .order_by(ChannelMetric.snapshot_date.asc())
        .all()
    )
    if len(rows) < 7:
        return None

    field_map = {"subscriber_count": "subscribers", "total_views": "daily_views", "video_count": None}
    field = field_map.get(goal.metric)
    if not field:
        return None

    if goal.metric == "subscriber_count":
        start_val = rows[0].subscribers
        end_val = rows[-1].subscribers
        daily_growth = (end_val - start_val) / max(len(rows), 1)
    elif goal.metric == "total_views":
        daily_growth = statistics.mean([r.daily_views for r in rows])
    else:
        return None

    if daily_growth <= 0:
        return None

    days_remaining = (goal.target_value - goal.current_value) / daily_growth
    eta_date = today + timedelta(days=int(days_remaining))
    return eta_date.strftime("%b %Y")


@router.get("/goals", response_model=list[GoalResponse])
def list_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goals = db.query(Goal).filter(Goal.user_id == current_user.id).all()
    return [
        GoalResponse(
            id=g.id, label=g.label, metric=g.metric,
            target_value=g.target_value, current_value=g.current_value,
            color=g.color, eta=g.eta, is_completed=g.is_completed,
            channel_id=g.channel_id,
        )
        for g in goals
    ]


@router.post("/goals", response_model=GoalResponse)
def create_goal(
    body: GoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel_id = None
    if body.channel_id:
        ch = db.query(Channel).filter(
            Channel.id == body.channel_id, Channel.user_id == current_user.id
        ).first()
        if not ch:
            raise HTTPException(status_code=404, detail="Channel not found")
        channel_id = ch.id

    goal = Goal(
        user_id=current_user.id,
        channel_id=channel_id,
        label=body.label,
        metric=body.metric,
        target_value=body.target_value,
        current_value=body.current_value,
        color=body.color,
    )
    db.add(goal)
    db.flush()
    goal.eta = _compute_eta(goal, db)
    db.commit()
    db.refresh(goal)

    return GoalResponse(
        id=goal.id, label=goal.label, metric=goal.metric,
        target_value=goal.target_value, current_value=goal.current_value,
        color=goal.color, eta=goal.eta, is_completed=goal.is_completed,
        channel_id=goal.channel_id,
    )


@router.put("/goals/{goal_id}", response_model=GoalResponse)
def update_goal(
    goal_id: UUID,
    body: GoalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    for field, val in body.model_dump(exclude_none=True).items():
        setattr(goal, field, val)

    goal.eta = _compute_eta(goal, db)
    db.commit()
    db.refresh(goal)

    return GoalResponse(
        id=goal.id, label=goal.label, metric=goal.metric,
        target_value=goal.target_value, current_value=goal.current_value,
        color=goal.color, eta=goal.eta, is_completed=goal.is_completed,
        channel_id=goal.channel_id,
    )


@router.delete("/goals/{goal_id}")
def delete_goal(
    goal_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(goal)
    db.commit()
    return {"detail": "Goal deleted"}
