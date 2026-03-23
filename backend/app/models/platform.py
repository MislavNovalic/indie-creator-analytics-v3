import uuid
from sqlalchemy import Column, String, Date, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base


class PlatformConnection(Base):
    __tablename__ = "platform_connections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(50), nullable=False)   # "twitch" | "substack" | "spotify"
    status = Column(String(20), default="connected")
    connected_at = Column(DateTime(timezone=True), server_default=func.now())
    # Aggregate stats snapshot (platform-specific shape)
    stats = Column(JSON, default=dict)

    user = relationship("User", back_populates="platform_connections")
    metrics = relationship("PlatformMetric", back_populates="connection", cascade="all, delete-orphan")


class PlatformMetric(Base):
    __tablename__ = "platform_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    connection_id = Column(UUID(as_uuid=True), ForeignKey("platform_connections.id", ondelete="CASCADE"), nullable=False)
    snapshot_date = Column(Date, nullable=False)
    # Flexible per-platform time-series data
    data = Column(JSON, default=dict)

    connection = relationship("PlatformConnection", back_populates="metrics")
