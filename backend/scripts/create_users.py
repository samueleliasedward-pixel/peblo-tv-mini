import sys
import os
from pathlib import Path

# Add the parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import SessionLocal
from app.models.user import User
from app.models.user import UserRole
from app.core.auth import get_password_hash

def create_users():
    db = SessionLocal()
    try:
        # Simple passwords (under 72 chars)
        admin_password = "admin123"
        editor_password = "editor123"
        
        # Check if users already exist
        admin = db.query(User).filter(User.email == "admin@peblo.com").first()
        if not admin:
            admin = User(
                email="admin@peblo.com",
                password_hash=get_password_hash(admin_password),
                role=UserRole.ADMIN
            )
            db.add(admin)
            print("✅ Admin user created")
        else:
            print("ℹ️ Admin user already exists")

        editor = db.query(User).filter(User.email == "editor@peblo.com").first()
        if not editor:
            editor = User(
                email="editor@peblo.com",
                password_hash=get_password_hash(editor_password),
                role=UserRole.EDITOR
            )
            db.add(editor)
            print("✅ Editor user created")
        else:
            print("ℹ️ Editor user already exists")

        db.commit()
        print("\n✅ Users ready!")
        print("Admin: admin@peblo.com / admin123")
        print("Editor: editor@peblo.com / editor123")
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_users()