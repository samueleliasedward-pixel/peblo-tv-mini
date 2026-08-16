import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models import Episode, Artwork
from app.models.artwork import ArtworkType

def link_thumbnails():
    db = SessionLocal()
    
    # Mapping of episode titles to thumbnail files
    thumbnail_mapping = {
        # Already linked - keep as is
        "The Lost Kite": "thumbnail/The-Lost-kite.jpg",
        "Rain on the Roof": "thumbnail/snowy-surprise.jpg",
        "A Bridge of Stones": "thumbnail/Delhi-Diaries.jpg",
        "The Midnight Market": "thumbnail/The-talking-peepal.jpg",
        "Footprints in Flour": "thumbnail/If-you-are-happy.jpg",
        "The Whistling Well": "thumbnail/counting-fun.jpg",
        
        # Newly added - to be linked
        "Grandmother's Map": "thumbnail/grandmothers-map.jpg",
        "The Runaway Cart": "thumbnail/the-runaway-cart.jpg",
        "Songs of the Sea": "thumbnail/songs-of-the-sea.jpg",
        "The Paper Boat": "thumbnail/the-paper-boat.jpg",
    }
    
    print("📸 Linking thumbnails to episodes...")
    print("-" * 50)
    
    linked_count = 0
    skipped_count = 0
    not_found = []
    
    # Get all episodes
    episodes = db.query(Episode).all()
    
    for episode in episodes:
        if episode.title in thumbnail_mapping:
            thumb_path = thumbnail_mapping[episode.title]
            full_path = f"uploads/{thumb_path}"
            
            # Check if thumbnail file exists
            if os.path.exists(full_path):
                # Check if artwork already exists for this episode and type
                existing = db.query(Artwork).filter(
                    Artwork.episode_id == episode.id,
                    Artwork.type == "thumbnail"
                ).first()
                
                if existing:
                    print(f"⏭️  Skipping {episode.title} - thumbnail already exists")
                    skipped_count += 1
                else:
                    # Get file size
                    size_bytes = os.path.getsize(full_path)
                    
                    # Create artwork record
                    artwork = Artwork(
                        episode_id=episode.id,
                        type=ArtworkType.THUMBNAIL,
                        file_path=thumb_path,
                        width=640,
                        height=360,
                        size_bytes=size_bytes
                    )
                    db.add(artwork)
                    print(f"✅ Linked: {episode.title} → {thumb_path}")
                    linked_count += 1
            else:
                not_found.append(f"{episode.title} → {thumb_path} (file not found)")
                print(f"❌ File not found: {thumb_path}")
    
    db.commit()
    
    print("-" * 50)
    print(f"\n📊 Summary:")
    print(f"  ✅ Linked: {linked_count} episodes")
    print(f"  ⏭️  Skipped: {skipped_count} episodes (already linked)")
    print(f"  ❌ Not found: {len(not_found)} files")
    
    if not_found:
        print("\n⚠️  Missing files:")
        for item in not_found:
            print(f"  - {item}")
    
    # Show all thumbnail artwork records
    print("\n📋 All thumbnail records in database:")
    thumbnails = db.query(Artwork).filter(Artwork.type == "thumbnail").all()
    for art in thumbnails:
        ep = db.query(Episode).filter(Episode.id == art.episode_id).first()
        if ep:
            print(f"  {ep.title} → {art.file_path}")
    
    db.close()

if __name__ == "__main__":
    link_thumbnails()