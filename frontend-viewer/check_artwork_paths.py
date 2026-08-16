import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models import Artwork

db = SessionLocal()
artwork = db.query(Artwork).all()
print("?? Artwork files:")
for art in artwork:
    print(f"  {art.type}: {art.file_path}")
db.close()
