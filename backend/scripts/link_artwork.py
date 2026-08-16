import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import SessionLocal
from app.models import Show, Season, Episode, Artwork
from app.models.artwork import ArtworkType

# Artwork mapping
artwork_mapping = {
    # Show posters
    "motis-many-lives": {
        "poster": "poster/motis-many-lives.jpg",
        "banner": "banner/motis-many-lives.jpg"
    },
    "tiny-tales-banyan-dadi": {
        "poster": "poster/tiny-tales.jpg"
    },
    "discover-india-with-moti": {
        "poster": "poster/discover-india.jpg"
    },
    "number-nest": {
        "poster": "poster/number-nest.jpg"
    },
    "curious-cubs": {
        "poster": "poster/curious-cubs.jpg"
    },
    "peblo-songs": {
        "poster": "poster/peblo-songs.jpg"
    },
    "peblo-songs-lyrical": {
        "poster": "poster/peblo-songs-lyrical.jpg"
    }
}

# Thumbnails for episodes
thumbnail_mapping = {
    "The Lost Kite": "thumbnail/The-Lost-kite.jpg",
    "Rain on the Roof": "thumbnail/snowy-surprise.jpg",
    "A Bridge of Stones": "thumbnail/Delhi-Diaries.jpg",
    "The Midnight Market": "thumbnail/The-talking-peepal.jpg",
    "Footprints in Flour": "thumbnail/If-you-are-happy.jpg",
    "The Whistling Well": "thumbnail/counting-fun.jpg"
}

def link_artwork():
    db = SessionLocal()
    try:
        print("📸 Linking artwork to shows and episodes...")
        
        # Get all shows
        shows = db.query(Show).all()
        
        for show in shows:
            slug = show.slug
            if slug in artwork_mapping:
                print(f"  Processing show: {show.title}")
                
                # Get or create poster artwork for first episode
                first_episode = db.query(Episode).join(Season).filter(
                    Season.show_id == show.id
                ).first()
                
                if first_episode:
                    # Check if artwork already exists
                    existing = db.query(Artwork).filter(
                        Artwork.episode_id == first_episode.id,
                        Artwork.type == "poster"
                    ).first()
                    
                    if not existing and "poster" in artwork_mapping[slug]:
                        poster_path = artwork_mapping[slug]["poster"]
                        if os.path.exists(f"uploads/{poster_path}"):
                            artwork = Artwork(
                                episode_id=first_episode.id,
                                type=ArtworkType.POSTER,
                                file_path=poster_path,
                                width=600,
                                height=900,
                                size_bytes=os.path.getsize(f"uploads/{poster_path}")
                            )
                            db.add(artwork)
                            print(f"    ✅ Added poster: {poster_path}")
                    
                    # Add banner for Moti
                    if slug == "motis-many-lives" and "banner" in artwork_mapping[slug]:
                        existing_banner = db.query(Artwork).filter(
                            Artwork.episode_id == first_episode.id,
                            Artwork.type == "banner"
                        ).first()
                        
                        if not existing_banner:
                            banner_path = artwork_mapping[slug]["banner"]
                            if os.path.exists(f"uploads/{banner_path}"):
                                artwork = Artwork(
                                    episode_id=first_episode.id,
                                    type=ArtworkType.BANNER,
                                    file_path=banner_path,
                                    width=1280,
                                    height=720,
                                    size_bytes=os.path.getsize(f"uploads/{banner_path}")
                                )
                                db.add(artwork)
                                print(f"    ✅ Added banner: {banner_path}")
        
        # Add thumbnails to episodes
        print("\n  Adding thumbnails...")
        episodes = db.query(Episode).all()
        
        for episode in episodes:
            if episode.title in thumbnail_mapping:
                existing = db.query(Artwork).filter(
                    Artwork.episode_id == episode.id,
                    Artwork.type == "thumbnail"
                ).first()
                
                if not existing:
                    thumb_path = thumbnail_mapping[episode.title]
                    if os.path.exists(f"uploads/{thumb_path}"):
                        artwork = Artwork(
                            episode_id=episode.id,
                            type=ArtworkType.THUMBNAIL,
                            file_path=thumb_path,
                            width=640,
                            height=360,
                            size_bytes=os.path.getsize(f"uploads/{thumb_path}")
                        )
                        db.add(artwork)
                        print(f"    ✅ Added thumbnail: {thumb_path} for {episode.title}")
        
        db.commit()
        print("\n✅ Artwork linking complete!")
        
        # Show summary
        total_artwork = db.query(Artwork).count()
        print(f"📊 Total artwork records: {total_artwork}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    link_artwork()