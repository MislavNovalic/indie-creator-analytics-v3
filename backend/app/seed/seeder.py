import random
from datetime import date, timedelta
from sqlalchemy.orm import Session
from ..models.user import User
from ..models.channel import Channel, Video
from ..models.metrics import ChannelMetric, VideoMetric
from ..models.insights import Goal
from ..core.security import get_password_hash

CHANNELS = [
    {
        "name": "CodeWithAlex",
        "handle": "@codewithalex",
        "description": "Python, FastAPI, and full-stack web development tutorials for developers of all levels.",
        "category": "Technology",
        "color": "#6366f1",
        "base_subs": 47200,
        "base_views": 3_800_000,
        "video_count": 142,
    },
    {
        "name": "DesignWithSara",
        "handle": "@designwithsara",
        "description": "UI/UX design, Figma tips, and product design walkthroughs.",
        "category": "Design",
        "color": "#ec4899",
        "base_subs": 28900,
        "base_views": 1_950_000,
        "video_count": 89,
    },
    {
        "name": "IndieGameDev",
        "handle": "@indiegamedev",
        "description": "Building indie games with Unity and Godot. Devlogs, tutorials, and game jams.",
        "category": "Gaming",
        "color": "#f59e0b",
        "base_subs": 91500,
        "base_views": 7_200_000,
        "video_count": 203,
    },
]

VIDEO_TITLES = {
    "Technology": [
        "FastAPI Tutorial: Build a REST API in 30 Minutes",
        "Python Async/Await Explained Simply",
        "Docker for Developers — Full Beginner Guide",
        "SQLAlchemy 2.0 — What's New?",
        "Vue 3 Composition API Deep Dive",
        "PostgreSQL Performance Tips You Need to Know",
        "How I Structure My FastAPI Projects",
        "Building a Real-Time Dashboard with WebSockets",
        "TypeScript Generics — No More Confusion",
        "Redis Caching Patterns for APIs",
        "CI/CD Pipeline with GitHub Actions",
        "The BEST Way to Handle Auth in FastAPI",
        "Pydantic v2 — Complete Migration Guide",
        "Deploying Python Apps with Docker Compose",
        "Full Stack Project: Vue + FastAPI + Postgres",
    ],
    "Design": [
        "Figma Auto Layout Masterclass 2025",
        "How to Design Dark Mode the Right Way",
        "10 UI Mistakes Every Designer Makes",
        "Component Library in Figma — From Scratch",
        "The Psychology of Color in UI Design",
        "Micro-interactions That Delight Users",
        "Designing for Accessibility: Practical Guide",
        "Design System: Cards, Spacing, Typography",
        "Prototyping Advanced Animations in Figma",
        "UX Case Study: Redesigning a Banking App",
        "Icon Design Principles Explained",
        "Grid Systems in Modern Web Design",
        "Mobile First Design Workflow",
        "Glassmorphism — When to Use It",
        "Designing Empty States That Convert",
    ],
    "Gaming": [
        "I Made a Game in 72 Hours — GMTK Game Jam",
        "Unity vs Godot in 2025 — My Honest Take",
        "Procedural Generation in Godot 4",
        "How I Added Juice to My Indie Game",
        "Shader Graph Tutorial for Beginners",
        "My Indie Game Hit 10,000 Downloads!",
        "Pathfinding Explained — A* Algorithm",
        "Making a Roguelike in Unity — Part 1",
        "Save System in Godot 4 (The Right Way)",
        "Pixel Art Animation for Your Game",
        "How to Market Your Indie Game on Zero Budget",
        "Enemy AI with State Machines in Unity",
        "Game Feel: Why Your Game Feels Bad",
        "2D Lighting in Godot 4 — Full Guide",
        "I Released My First Steam Game!",
    ],
}


def _jitter(value: int, pct: float = 0.08) -> int:
    delta = int(value * pct)
    return max(0, value + random.randint(-delta, delta))


def seed_database(db: Session) -> None:
    existing = db.query(User).filter(User.email == "demo@example.com").first()
    if existing:
        return

    # ── Demo user ────────────────────────────────────────────────────────────
    user = User(
        email="demo@example.com",
        hashed_password=get_password_hash("demo1234"),
        display_name="Alex Creator",
        is_active=True,
    )
    db.add(user)
    db.flush()

    for ch_data in CHANNELS:
        # ── Channel ──────────────────────────────────────────────────────────
        channel = Channel(
            user_id=user.id,
            name=ch_data["name"],
            handle=ch_data["handle"],
            description=ch_data["description"],
            category=ch_data["category"],
            color=ch_data["color"],
            platform="youtube",
            subscriber_count=ch_data["base_subs"],
            total_views=ch_data["base_views"],
            video_count=ch_data["video_count"],
        )
        db.add(channel)
        db.flush()

        # ── Channel metrics — 365 days ────────────────────────────────────
        subs = ch_data["base_subs"] - random.randint(2000, 5000)
        for i in range(365):
            day = date.today() - timedelta(days=365 - i)
            growth = random.randint(20, 180) if random.random() > 0.15 else random.randint(-10, 10)
            subs = max(0, subs + growth)
            daily_views = _jitter(int(ch_data["base_views"] / 365), 0.35)
            db.add(ChannelMetric(
                channel_id=channel.id,
                snapshot_date=day,
                subscribers=subs,
                daily_views=daily_views,
                watch_time_hrs=round(daily_views * random.uniform(0.05, 0.10), 1),
                impressions=_jitter(daily_views * 8, 0.2),
                ctr=round(random.uniform(0.032, 0.078), 4),
            ))

        # ── Videos ───────────────────────────────────────────────────────
        titles = VIDEO_TITLES[ch_data["category"]]
        for idx, title in enumerate(titles):
            published = date.today() - timedelta(days=random.randint(7, 300))
            age_days = (date.today() - published).days
            base_v = random.randint(8_000, 180_000)
            video = Video(
                channel_id=channel.id,
                title=title,
                external_id=f"yt_{random.randint(100000, 999999)}",
                published_at=published,
                views=base_v,
                likes=int(base_v * random.uniform(0.04, 0.09)),
                comments=int(base_v * random.uniform(0.005, 0.02)),
                duration_secs=random.randint(420, 3600),
                tags=ch_data["category"].lower().split(),
            )
            db.add(video)
            db.flush()

            # Per-video daily metrics
            daily_v = max(50, base_v // age_days)
            for d in range(min(age_days, 90)):
                snap = published + timedelta(days=d)
                decay = max(0.05, 1 - d * 0.015)
                v = _jitter(int(daily_v * decay), 0.3)
                db.add(VideoMetric(
                    video_id=video.id,
                    snapshot_date=snap,
                    views=v,
                    likes=int(v * random.uniform(0.04, 0.09)),
                    comments=int(v * random.uniform(0.005, 0.02)),
                ))

    # ── Seed default goals for the demo user ─────────────────────────────────
    first_channel = db.query(Channel).filter(Channel.user_id == user.id).first()
    default_goals = [
        Goal(user_id=user.id, channel_id=first_channel.id if first_channel else None,
             label="100K Subscribers", metric="subscriber_count",
             target_value=100_000, current_value=47_200, color="#6366f1", eta="Aug 2026"),
        Goal(user_id=user.id, channel_id=first_channel.id if first_channel else None,
             label="10M Total Views", metric="total_views",
             target_value=10_000_000, current_value=3_800_000, color="#10b981", eta="Dec 2026"),
        Goal(user_id=user.id, channel_id=first_channel.id if first_channel else None,
             label="200 Videos Published", metric="video_count",
             target_value=200, current_value=142, color="#f59e0b", eta="May 2026"),
    ]
    for g in default_goals:
        db.add(g)

    db.commit()
    print("✅  Seed data loaded — demo@example.com / demo1234")
