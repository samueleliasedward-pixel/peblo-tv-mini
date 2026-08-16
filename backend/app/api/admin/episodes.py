from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.auth import get_current_editor
from app.models.user import User
from app.models.episode import Episode
from app.models.season import Season
from pydantic import BaseModel

router = APIRouter()

class EpisodeCreate(BaseModel):
    season_id: int
    episode_number: int
    title: str
    synopsis: Optional[str] = None
    duration_seconds: Optional[int] = None
    language: str
    content_group: str
    category: Optional[str] = None
    is_published: bool = False

class EpisodeUpdate(BaseModel):
    episode_number: Optional[int] = None
    title: Optional[str] = None
    synopsis: Optional[str] = None
    duration_seconds: Optional[int] = None
    language: Optional[str] = None
    content_group: Optional[str] = None
    category: Optional[str] = None
    is_published: Optional[bool] = None

class EpisodeResponse(BaseModel):
    id: int
    season_id: int
    episode_number: int
    title: str
    synopsis: Optional[str]
    duration_seconds: Optional[int]
    language: str
    content_group: str
    category: Optional[str]
    is_published: bool
    
    class Config:
        from_attributes = True

@router.get("/", response_model=list[EpisodeResponse])
async def get_episodes(
    season_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    query = db.query(Episode)
    if season_id:
        query = query.filter(Episode.season_id == season_id)
    return query.all()

@router.post("/", response_model=EpisodeResponse)
async def create_episode(
    episode_data: EpisodeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    season = db.query(Season).filter(Season.id == episode_data.season_id).first()
    if not season:
        raise HTTPException(status_code=404, detail="Season not found")
    
    existing = db.query(Episode).filter(
        Episode.season_id == episode_data.season_id,
        Episode.episode_number == episode_data.episode_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Episode number already exists in this season")
    
    existing_group = db.query(Episode).filter(
        Episode.content_group == episode_data.content_group,
        Episode.language == episode_data.language
    ).first()
    if existing_group:
        raise HTTPException(status_code=400, detail="(content_group, language) must be unique")
    
    episode = Episode(**episode_data.dict())
    db.add(episode)
    db.commit()
    db.refresh(episode)
    return episode

@router.get("/{episode_id}", response_model=EpisodeResponse)
async def get_episode(
    episode_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    episode = db.query(Episode).filter(Episode.id == episode_id).first()
    if not episode:
        raise HTTPException(status_code=404, detail="Episode not found")
    return episode

@router.put("/{episode_id}", response_model=EpisodeResponse)
async def update_episode(
    episode_id: int,
    episode_data: EpisodeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    episode = db.query(Episode).filter(Episode.id == episode_id).first()
    if not episode:
        raise HTTPException(status_code=404, detail="Episode not found")
    
    for key, value in episode_data.dict(exclude_unset=True).items():
        setattr(episode, key, value)
    
    db.commit()
    db.refresh(episode)
    return episode

@router.delete("/{episode_id}")
async def delete_episode(
    episode_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    episode = db.query(Episode).filter(Episode.id == episode_id).first()
    if not episode:
        raise HTTPException(status_code=404, detail="Episode not found")
    
    db.delete(episode)
    db.commit()
    return {"message": "Episode deleted successfully"}