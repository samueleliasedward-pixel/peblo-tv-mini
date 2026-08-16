from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.auth import get_current_editor
from app.models.user import User
from app.models.season import Season
from app.models.show import Show
from pydantic import BaseModel

router = APIRouter()

class SeasonCreate(BaseModel):
    show_id: int
    season_number: int
    title: Optional[str] = None

class SeasonUpdate(BaseModel):
    season_number: Optional[int] = None
    title: Optional[str] = None

class SeasonResponse(BaseModel):
    id: int
    show_id: int
    season_number: int
    title: Optional[str]
    
    class Config:
        from_attributes = True

@router.get("/", response_model=list[SeasonResponse])
async def get_seasons(
    show_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    query = db.query(Season)
    if show_id:
        query = query.filter(Season.show_id == show_id)
    return query.all()

@router.post("/", response_model=SeasonResponse)
async def create_season(
    season_data: SeasonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    show = db.query(Show).filter(Show.id == season_data.show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    
    existing = db.query(Season).filter(
        Season.show_id == season_data.show_id,
        Season.season_number == season_data.season_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Season number already exists for this show")
    
    season = Season(**season_data.dict())
    db.add(season)
    db.commit()
    db.refresh(season)
    return season

@router.get("/{season_id}", response_model=SeasonResponse)
async def get_season(
    season_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    season = db.query(Season).filter(Season.id == season_id).first()
    if not season:
        raise HTTPException(status_code=404, detail="Season not found")
    return season

@router.put("/{season_id}", response_model=SeasonResponse)
async def update_season(
    season_id: int,
    season_data: SeasonUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    season = db.query(Season).filter(Season.id == season_id).first()
    if not season:
        raise HTTPException(status_code=404, detail="Season not found")
    
    for key, value in season_data.dict(exclude_unset=True).items():
        setattr(season, key, value)
    
    db.commit()
    db.refresh(season)
    return season

@router.delete("/{season_id}")
async def delete_season(
    season_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    season = db.query(Season).filter(Season.id == season_id).first()
    if not season:
        raise HTTPException(status_code=404, detail="Season not found")
    
    db.delete(season)
    db.commit()
    return {"message": "Season deleted successfully"}