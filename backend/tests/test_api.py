import pytest
from fastapi.testclient import TestClient
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import app
from app.core.database import SessionLocal
from app.models.user import User
from app.core.auth import get_password_hash

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_test_user():
    """Create a test user before running tests"""
    db = SessionLocal()
    try:
        # Check if admin exists
        admin = db.query(User).filter(User.email == "admin@peblo.com").first()
        if not admin:
            admin = User(
                email="admin@peblo.com",
                password_hash=get_password_hash("admin123"),
                role="admin"
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_login():
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@peblo.com", "password": "admin123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_catalog():
    response = client.get("/api/v1/catalog/")
    assert response.status_code == 200
    data = response.json()
    assert "sections" in data

def test_search():
    response = client.get("/api/v1/catalog/search?q=Moti")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data

def test_unauthorized_access():
    response = client.get("/api/admin/shows/")
    assert response.status_code == 401