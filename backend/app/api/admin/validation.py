from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.core.database import get_db
from app.core.auth import get_current_admin, get_current_editor
from app.models.user import User
from app.models.episode import Episode
from app.models.show import Show
from app.models.artwork import Artwork
from app.core.config import settings

router = APIRouter()

def get_validation_errors(db: Session) -> Dict[str, Any]:
    """Generate validation report for all episodes"""
    
    errors = {
        "blocking": [],
        "warnings": [],
        "summary": {
            "total_episodes": 0,
            "published_episodes": 0,
            "draft_episodes": 0,
            "episodes_with_issues": 0,
            "shows_without_section": 0
        }
    }
    
    # Get all episodes
    episodes = db.query(Episode).all()
    errors["summary"]["total_episodes"] = len(episodes)
    errors["summary"]["published_episodes"] = len([e for e in episodes if e.is_published])
    errors["summary"]["draft_episodes"] = len([e for e in episodes if not e.is_published])
    
    # Group shows that have at least one published episode
    shows_with_published = {}
    for ep in episodes:
        if ep.is_published and ep.season and ep.season.show:
            show_id = ep.season.show.id
            if show_id not in shows_with_published:
                shows_with_published[show_id] = {
                    "show": ep.season.show,
                    "episodes": []
                }
            shows_with_published[show_id]["episodes"].append(ep)
    
    # Check each show with published episodes
    for show_id, show_data in shows_with_published.items():
        show = show_data["show"]
        has_artwork = False
        has_duration = True
        
        # Check if any episode in this show has artwork
        for ep in show_data["episodes"]:
            artwork = db.query(Artwork).filter(Artwork.episode_id == ep.id).all()
            if artwork:
                has_artwork = True
            if not ep.duration_seconds:
                has_duration = False
        
        # Check section
        if not show.section:
            errors["blocking"].append({
                "episode_id": None,
                "episode_title": None,
                "show_title": show.title,
                "issue": "Show has no section",
                "details": f"Published show '{show.title}' must have a section",
                "severity": "blocking"
            })
        
        # Check artwork
        if not has_artwork:
            errors["blocking"].append({
                "episode_id": None,
                "episode_title": None,
                "show_title": show.title,
                "issue": "No artwork uploaded",
                "details": f"Published show '{show.title}' must have at least one artwork",
                "severity": "blocking"
            })
        
        # Check duration
        if not has_duration:
            errors["blocking"].append({
                "episode_id": None,
                "episode_title": None,
                "show_title": show.title,
                "issue": "Missing duration",
                "details": f"Some episodes in '{show.title}' are missing duration",
                "severity": "blocking"
            })
    
    # Check Season 0 warnings
    for ep in episodes:
        if ep.season and ep.season.season_number == 0:
            errors["warnings"].append({
                "episode_id": ep.id,
                "episode_title": ep.title,
                "show_title": ep.season.show.title if ep.season.show else "Unknown",
                "issue": "Season 0 is reserved for trailers",
                "details": "This episode is in Season 0 and will be treated as a trailer",
                "severity": "info"
            })
    
    errors["summary"]["episodes_with_issues"] = len(errors["blocking"])
    
    return errors

@router.get("/report")
async def get_validation_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    """Get validation report for all episodes"""
    return get_validation_errors(db)