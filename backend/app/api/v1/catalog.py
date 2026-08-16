from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
import json
import os
from typing import Optional, List

from app.core.config import settings
from app.core.database import get_db
from sqlalchemy.orm import Session

router = APIRouter()

def get_catalogue():
    """Read the published catalogue file"""
    catalogue_path = os.path.join(settings.LOCAL_STORAGE_PATH, "catalogue.json")
    
    if not os.path.exists(catalogue_path):
        raise HTTPException(
            status_code=404,
            detail="Catalogue not found. Please publish first."
        )
    
    try:
        with open(catalogue_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error reading catalogue: {str(e)}"
        )

@router.get("/")
async def get_full_catalogue():
    """Get the full published catalogue"""
    return get_catalogue()

@router.get("/search")
async def search_catalogue(
    q: Optional[str] = Query(None, description="Search query (matches title, show title, category)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    language: Optional[str] = Query(None, description="Filter by language (en, hi)"),
    section: Optional[str] = Query(None, description="Filter by section (featured, series, minisodes, songs)")
):
    """Search the catalogue with filters"""
    catalogue = get_catalogue()
    results = []
    
    # Flatten all episodes from the catalogue
    for section_item in catalogue.get("sections", []):
        for show in section_item.get("shows", []):
            for season in show.get("seasons", []):
                for episode in season.get("episodes", []):
                    # Get languages from the episode
                    languages = []
                    if episode.get("languages"):
                        languages = [lang.get("language") for lang in episode.get("languages", []) if lang.get("language")]
                    
                    # Build searchable data
                    episode_data = {
                        "id": episode.get("id"),
                        "title": episode.get("title"),
                        "episode_number": episode.get("episode_number"),
                        "synopsis": episode.get("synopsis"),
                        "duration_seconds": episode.get("duration_seconds"),
                        "category": episode.get("category"),
                        "show_title": show.get("title"),
                        "show_slug": show.get("slug"),
                        "season_number": season.get("season_number"),
                        "section": section_item.get("name"),
                        "languages": languages,
                        "artwork": episode.get("artwork", {})
                    }
                    results.append(episode_data)
    
    # Apply filters
    if q:
        q_lower = q.lower()
        filtered = []
        for r in results:
            # Search in title, show_title, and category
            title_match = q_lower in r.get("title", "").lower()
            show_match = q_lower in r.get("show_title", "").lower()
            category_match = r.get("category") and q_lower in r.get("category").lower()
            
            if title_match or show_match or category_match:
                filtered.append(r)
        results = filtered
    
    if category:
        results = [r for r in results if r.get("category") == category]
    
    if language:
        results = [r for r in results if language in r.get("languages", [])]
    
    if section:
        results = [r for r in results if r.get("section") == section]
    
    return {
        "results": results,
        "total": len(results),
        "filters": {
            "q": q,
            "category": category,
            "language": language,
            "section": section
        }
    }

@router.get("/show/{show_slug}")
async def get_show_detail(show_slug: str):
    """Get detailed information about a specific show"""
    catalogue = get_catalogue()
    
    for section in catalogue.get("sections", []):
        for show in section.get("shows", []):
            if show.get("slug") == show_slug:
                return {
                    "id": show.get("id"),
                    "title": show.get("title"),
                    "slug": show.get("slug"),
                    "synopsis": show.get("synopsis"),
                    "section": section.get("name"),
                    "seasons": show.get("seasons", [])
                }
    
    raise HTTPException(status_code=404, detail=f"Show '{show_slug}' not found")