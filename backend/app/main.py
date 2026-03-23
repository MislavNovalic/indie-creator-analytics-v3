from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, SessionLocal, Base
from .models import User, Channel, Video, ChannelMetric, VideoMetric, PlatformConnection, PlatformMetric, Goal  # noqa: F401 — registers ORM models
from .api.router import api_router
from .seed.seeder import seed_database

app = FastAPI(
    title="Indie Creator Analytics API",
    version="1.0.0",
    description="Open-source YouTube analytics for indie creators",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:9000",
        "http://frontend:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok", "service": "indie-creator-analytics"}
