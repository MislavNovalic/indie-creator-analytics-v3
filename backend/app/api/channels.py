from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.channel import Channel, Video
from ..schemas.channel import ChannelResponse, VideoResponse
from ..core.deps import get_current_user

router = APIRouter(prefix="/channels", tags=["channels"])


@router.get("", response_model=List[ChannelResponse])
def list_channels(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Channel).filter(Channel.user_id == current_user.id).all()


@router.get("/{channel_id}", response_model=ChannelResponse)
def get_channel(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.user_id == current_user.id,
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return channel


@router.get("/{channel_id}/videos", response_model=List[VideoResponse])
def list_videos(
    channel_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    sort: str = "views",
    order: str = "desc",
):
    channel = db.query(Channel).filter(
        Channel.id == channel_id,
        Channel.user_id == current_user.id,
    ).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    query = db.query(Video).filter(Video.channel_id == channel_id)
    sort_col = getattr(Video, sort, Video.views)
    if order == "desc":
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())
    return query.all()
