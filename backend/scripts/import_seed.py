import json
import sys
import os
from pathlib import Path

# Add the parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models import Show, Season, Episode, Artwork
from app.models.show import ShowStatus

def load_reference():
    with open('reference.json', 'r') as f:
        return json.load(f)

def load_seed():
    with open('seed_shows.json', 'r') as f:
        return json.load(f)

def validate_episode(episode, ref):
    errors = []
    
    # Check section
    if episode.get('section') not in ref['sections']:
        errors.append(f"Invalid section: {episode.get('section')}")
    
    # Check language
    if episode.get('language') not in ref['languages']:
        errors.append(f"Invalid language: {episode.get('language')}")
    
    # Check categories
    if episode.get('categories'):
        for cat in episode['categories']:
            if cat not in ref['categories']:
                errors.append(f"Invalid category: {cat}")
    
    # Check artwork availability
    if not episode.get('artwork_available'):
        errors.append("No artwork uploaded")
    
    # Check season 0 is trailer
    if episode.get('season_number') == 0 and 'Trailer' not in episode.get('episode_title', ''):
        errors.append("Season 0 must be a trailer")
    
    # Check duration exists if status is published
    if episode.get('status') == 'published' and not episode.get('duration_seconds'):
        errors.append("Published episode missing duration")
    
    return errors

def import_seed():
    print("📚 Loading data...")
    ref = load_reference()
    episodes = load_seed()
    
    db = SessionLocal()
    
    try:
        print(f"📊 Processing {len(episodes)} episodes...")
        
        validation_errors = []
        show_map = {}  # slug -> show
        
        for ep_data in episodes:
            # Validate
            errors = validate_episode(ep_data, ref)
            if errors:
                validation_errors.append({
                    'episode_id': ep_data['episode_id'],
                    'errors': errors
                })
                continue
            
            # Get or create show
            show_slug = ep_data['slug']
            if show_slug not in show_map:
                show = db.query(Show).filter(Show.slug == show_slug).first()
                if not show:
                    show = Show(
                        title=ep_data['show_title'],
                        slug=show_slug,
                        synopsis=ep_data['synopsis'],
                        section=ep_data['section'],
                        status=ShowStatus.PUBLISHED if ep_data['status'] == 'published' else ShowStatus.DRAFT
                    )
                    db.add(show)
                    db.flush()
                show_map[show_slug] = show
            
            show = show_map[show_slug]
            
            # Get or create season
            season = db.query(Season).filter(
                Season.show_id == show.id,
                Season.season_number == ep_data['season_number']
            ).first()
            
            if not season:
                season = Season(
                    show_id=show.id,
                    season_number=ep_data['season_number'],
                    title=f"Season {ep_data['season_number']}" if ep_data['season_number'] > 0 else "Trailers"
                )
                db.add(season)
                db.flush()
            
            # Check for duplicate content_group + language
            existing = db.query(Episode).filter(
                Episode.content_group == ep_data['content_group'],
                Episode.language == ep_data['language']
            ).first()
            
            if existing:
                validation_errors.append({
                    'episode_id': ep_data['episode_id'],
                    'errors': [f"Duplicate content_group '{ep_data['content_group']}' with language '{ep_data['language']}'"]
                })
                continue
            
            # Create episode
            episode = Episode(
                season_id=season.id,
                episode_number=ep_data['episode_number'],
                title=ep_data['episode_title'],
                synopsis=ep_data['synopsis'],
                duration_seconds=ep_data.get('duration_seconds'),
                language=ep_data['language'],
                content_group=ep_data['content_group'],
                category=ep_data['categories'][0] if ep_data.get('categories') else None,
                is_published=ep_data['status'] == 'published'
            )
            db.add(episode)
            
            print(f"✅ Imported: {ep_data['episode_id']} - {ep_data['episode_title']}")
        
        # Commit all changes
        db.commit()
        
        # Print validation report
        print("\n" + "="*50)
        print("📋 VALIDATION REPORT")
        print("="*50)
        
        if validation_errors:
            print(f"\n❌ Found {len(validation_errors)} issues:\n")
            for error in validation_errors:
                print(f"Episode {error['episode_id']}:")
                for err in error['errors']:
                    print(f"  - {err}")
                print()
        else:
            print("\n✅ All episodes validated successfully!")
        
        print(f"\n📊 Summary:")
        print(f"  - Total episodes imported: {len(episodes)}")
        print(f"  - Shows: {len(show_map)}")
        print(f"  - Issues found: {len(validation_errors)}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    import_seed()
