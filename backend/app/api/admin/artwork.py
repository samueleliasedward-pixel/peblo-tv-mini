from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from PIL import Image
import io
import os
import uuid

from app.core.database import get_db
from app.core.auth import get_current_editor
from app.models.user import User
from app.models.episode import Episode
from app.models.artwork import Artwork, ArtworkType
from app.core.config import settings

router = APIRouter()

ARTWORK_SPECS = {
    "poster": {
        "aspect": (2, 3),
        "target_width": 600,
        "target_height": 900,
        "max_kb": 200,
        "tolerance": 0.1
    },
    "banner": {
        "aspect": (16, 9),
        "target_width": 1280,
        "target_height": 720,
        "max_kb": 200,
        "tolerance": 0.1
    },
    "thumbnail": {
        "aspect": (16, 9),
        "target_width": 640,
        "target_height": 360,
        "max_kb": 200,
        "tolerance": 0.1
    }
}

def validate_image(image_data: bytes, artwork_type: str):
    try:
        img = Image.open(io.BytesIO(image_data))
        width, height = img.size
        file_size_kb = len(image_data) / 1024
        
        spec = ARTWORK_SPECS.get(artwork_type)
        if not spec:
            return 0, 0, False, f"Invalid artwork type: {artwork_type}"
        
        if file_size_kb > spec["max_kb"]:
            return width, height, False, f"File size {file_size_kb:.1f}KB exceeds {spec['max_kb']}KB limit"
        
        actual_ratio = width / height
        expected_ratio = spec["aspect"][0] / spec["aspect"][1]
        tolerance = spec.get("tolerance", 0.1)
        ratio_diff = abs(actual_ratio - expected_ratio) / expected_ratio
        
        if ratio_diff > tolerance:
            return width, height, False, f"Aspect ratio {width}:{height} does not match expected {spec['aspect'][0]}:{spec['aspect'][1]}"
        
        # Check minimum dimensions
        min_width = spec["target_width"] * (1 - tolerance)
        min_height = spec["target_height"] * (1 - tolerance)
        if width < min_width or height < min_height:
            return width, height, False, f"Image too small. Expected ~{spec['target_width']}x{spec['target_height']}, got {width}x{height}"
        
        return width, height, True, "Valid"
    except Exception as e:
        return 0, 0, False, f"Error processing image: {str(e)}"

@router.post("/upload/{episode_id}")
async def upload_artwork(
    episode_id: int,
    artwork_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_editor)
):
    if artwork_type not in ["poster", "banner", "thumbnail"]:
        raise HTTPException(status_code=400, detail="Invalid artwork type")
    
    episode = db.query(Episode).filter(Episode.id == episode_id).first()
    if not episode:
        raise HTTPException(status_code=404, detail=f"Episode {episode_id} not found")
    
    try:
        contents = await file.read()
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
    
    width, height, is_valid, error_msg = validate_image(contents, artwork_type)
    
    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail=f"❌ {artwork_type.capitalize()} upload failed: {error_msg}"
        )
    
    upload_dir = os.path.join(settings.LOCAL_STORAGE_PATH, artwork_type)
    os.makedirs(upload_dir, exist_ok=True)
    
    ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    unique_name = f"{uuid.uuid4()}.{ext}"
    storage_path = os.path.join(artwork_type, unique_name)
    full_path = os.path.join(settings.LOCAL_STORAGE_PATH, storage_path)
    
    with open(full_path, "wb") as f:
        f.write(contents)
    
    # Check if artwork already exists for this episode and type
    existing = db.query(Artwork).filter(
        Artwork.episode_id == episode_id,
        Artwork.type == artwork_type
    ).first()
    
    if existing:
        old_path = os.path.join(settings.LOCAL_STORAGE_PATH, existing.file_path)
        if os.path.exists(old_path):
            os.remove(old_path)
        existing.file_path = storage_path
        existing.width = width
        existing.height = height
        existing.size_bytes = len(contents)
        db.commit()
        db.refresh(existing)
        artwork = existing
    else:
        artwork = Artwork(
            episode_id=episode_id,
            type=artwork_type,
            file_path=storage_path,
            width=width,
            height=height,
            size_bytes=len(contents)
        )
        db.add(artwork)
        db.commit()
        db.refresh(artwork)
    
    return {
        "message": f"✅ {artwork_type.capitalize()} uploaded successfully",
        "id": artwork.id,
        "episode_id": episode_id,
        "type": artwork_type,
        "url": f"/uploads/{storage_path}",
        "width": width,
        "height": height,
        "size_kb": round(len(contents) / 1024, 1)
    }