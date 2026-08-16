from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.auth import get_current_editor
from app.models.user import User
from app.models.show import Show, ShowStatus
from app.models.season import Season
from app.models.episode import Episode
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

# Pydantic schemas
class ShowCreate(BaseModel):
    title: str
    slug: str
    synopsis: Optional[str] = None
    section: Optional[str] = None
    status: str = "draft"

class ShowUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    synopsis: Optional[str] = None
    section: Optional[str] = None
    status: Optional[str] = None

class ShowResponse(BaseModel):
    id: int
    title: str
    slug: str
    synopsis: Optional[str]
    section: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[ShowResponse])
async def get_shows(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    """Get all shows"""
    shows = db.query(Show).all()
    return shows

@router.post("/", response_model=ShowResponse)
async def create_show(
    show_data: ShowCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    """Create a new show"""
    # Check if slug exists
    existing = db.query(Show).filter(Show.slug == show_data.slug).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Show with slug '{show_data.slug}' already exists"
        )
    
    # Map status string to enum
    status_map = {
        "draft": ShowStatus.DRAFT,
        "published": ShowStatus.PUBLISHED,
        "archived": ShowStatus.ARCHIVED
    }
    status = status_map.get(show_data.status, ShowStatus.DRAFT)
    
    show = Show(
        title=show_data.title,
        slug=show_data.slug,
        synopsis=show_data.synopsis,
        section=show_data.section,
        status=status
    )
    db.add(show)
    db.commit()
    db.refresh(show)
    return show

@router.get("/{show_id}", response_model=ShowResponse)
async def get_show(
    show_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    """Get a specific show"""
    show = db.query(Show).filter(Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    return show

@router.put("/{show_id}", response_model=ShowResponse)
async def update_show(
    show_id: int,
    show_data: ShowUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    """Update a show"""
    show = db.query(Show).filter(Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    
    if show_data.title is not None:
        show.title = show_data.title
    if show_data.slug is not None:
        show.slug = show_data.slug
    if show_data.synopsis is not None:
        show.synopsis = show_data.synopsis
    if show_data.section is not None:
        show.section = show_data.section
    if show_data.status is not None:
        status_map = {
            "draft": ShowStatus.DRAFT,
            "published": ShowStatus.PUBLISHED,
            "archived": ShowStatus.ARCHIVED
        }
        show.status = status_map.get(show_data.status, ShowStatus.DRAFT)
    
    db.commit()
    db.refresh(show)
    return show

@router.delete("/{show_id}")
async def delete_show(
    show_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    """Delete a show"""
    show = db.query(Show).filter(Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    
    db.delete(show)
    db.commit()
    return {"message": "Show deleted successfully"}