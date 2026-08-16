from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import json
import os
import uuid
from typing import List, Dict, Any

from app.core.database import get_db
from app.core.auth import get_current_admin
from app.models.user import User
from app.models.show import Show
from app.models.season import Season
from app.models.episode import Episode
from app.models.artwork import Artwork
from app.models.publish_run import PublishRun, PublishStatus
from app.core.config import settings

router = APIRouter()

def build_catalogue(db: Session) -> Dict[str, Any]:
    """Build the catalogue JSON from published episodes"""
    
    episodes = db.query(Episode).filter(
        Episode.is_published == True
    ).all()
    
    catalogue = {
        "sections": {},
        "published_at": datetime.utcnow().isoformat(),
        "total_episodes": len(episodes)
    }
    
    grouped_episodes = {}
    for ep in episodes:
        if ep.content_group not in grouped_episodes:
            grouped_episodes[ep.content_group] = []
        grouped_episodes[ep.content_group].append(ep)
    
    for ep in episodes:
        show = ep.season.show if ep.season and ep.season.show else None
        if not show:
            continue
            
        section = show.section or "uncategorized"
        
        if section not in catalogue["sections"]:
            catalogue["sections"][section] = {
                "name": section,
                "shows": {}
            }
        
        if show.id not in catalogue["sections"][section]["shows"]:
            catalogue["sections"][section]["shows"][show.id] = {
                "id": show.id,
                "title": show.title,
                "slug": show.slug,
                "synopsis": show.synopsis,
                "seasons": {}
            }
        
        season = ep.season
        if season:
            season_num = season.season_number
            if season_num == 0:
                continue
                
            if season_num not in catalogue["sections"][section]["shows"][show.id]["seasons"]:
                catalogue["sections"][section]["shows"][show.id]["seasons"][season_num] = {
                    "season_number": season_num,
                    "title": season.title or f"Season {season_num}",
                    "episodes": []
                }
            
            episode_data = {
                "id": ep.id,
                "episode_number": ep.episode_number,
                "title": ep.title,
                "synopsis": ep.synopsis,
                "duration_seconds": ep.duration_seconds,
                "category": ep.category,
                "content_group": ep.content_group,
                "language": ep.language,
                "languages": [],
                "artwork": {}
            }
            
            group_episodes = grouped_episodes.get(ep.content_group, [])
            for group_ep in group_episodes:
                if group_ep.id == ep.id:
                    episode_data["languages"].append({
                        "language": group_ep.language,
                        "title": group_ep.title,
                        "duration_seconds": group_ep.duration_seconds
                    })
            
            artwork = db.query(Artwork).filter(Artwork.episode_id == ep.id).all()
            for art in artwork:
                art_type = art.type.lower()
                episode_data["artwork"][art_type] = {
                    "url": f"/uploads/{art.file_path}",
                    "width": art.width,
                    "height": art.height
                }
            
            catalogue["sections"][section]["shows"][show.id]["seasons"][season_num]["episodes"].append(episode_data)
    
    for section in catalogue["sections"]:
        catalogue["sections"][section]["shows"] = list(catalogue["sections"][section]["shows"].values())
        for show in catalogue["sections"][section]["shows"]:
            show["seasons"] = list(show["seasons"].values())
            for season in show["seasons"]:
                season["episodes"] = sorted(season["episodes"], key=lambda x: x["episode_number"])
    
    catalogue["sections"] = list(catalogue["sections"].values())
    
    return catalogue

@router.post("/publish")
async def publish_catalogue(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Publish the catalogue - only admins can publish"""
    
    publish_run = PublishRun(
        triggered_by=current_user.email,
        status=PublishStatus.RUNNING
    )
    db.add(publish_run)
    db.commit()
    db.refresh(publish_run)
    
    try:
        catalogue_data = build_catalogue(db)
        
        temp_dir = settings.LOCAL_STORAGE_PATH
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, f"catalogue_{uuid.uuid4()}.json")
        final_path = os.path.join(temp_dir, "catalogue.json")
        
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(catalogue_data, f, indent=2, ensure_ascii=False)
        
        os.replace(temp_path, final_path)
        
        publish_run.status = PublishStatus.SUCCESS
        publish_run.completed_at = datetime.utcnow()
        publish_run.shows_count = len(catalogue_data.get("sections", []))
        publish_run.episodes_count = catalogue_data.get("total_episodes", 0)
        publish_run.extra_data = {
            "catalogue_path": final_path,
            "sections": len(catalogue_data.get("sections", []))
        }
        db.commit()
        
        return {
            "message": "Catalogue published successfully!",
            "run_id": publish_run.id,
            "shows": publish_run.shows_count,
            "episodes": publish_run.episodes_count,
            "published_at": publish_run.completed_at.isoformat()
        }
        
    except Exception as e:
        publish_run.status = PublishStatus.FAILED
        publish_run.error_message = str(e)
        publish_run.completed_at = datetime.utcnow()
        db.commit()
        
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Publish failed: {str(e)}"
        )

@router.get("/runs")
async def get_publish_runs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    limit: int = 10
):
    """Get publish run history"""
    runs = db.query(PublishRun).order_by(
        PublishRun.started_at.desc()
    ).limit(limit).all()
    
    return {
        "runs": [
            {
                "id": run.id,
                "triggered_by": run.triggered_by,
                "status": run.status,
                "shows_count": run.shows_count,
                "episodes_count": run.episodes_count,
                "error_message": run.error_message,
                "started_at": run.started_at.isoformat() if run.started_at else None,
                "completed_at": run.completed_at.isoformat() if run.completed_at else None
            }
            for run in runs
        ]
    }