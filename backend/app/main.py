from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.database import engine, Base
from app.core.config import settings
from app.api.auth import router as auth_router
from app.api.admin.artwork import router as artwork_router
from app.api.admin.validation import router as validation_router
from app.api.admin.publish import router as publish_router
from app.api.admin.shows import router as shows_router
from app.api.admin.seasons import router as seasons_router
from app.api.admin.episodes import router as episodes_router
from app.api.v1.catalog import router as catalog_router

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Peblo TV API",
    version="1.0.0",
    description="Content management and publishing API"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for uploaded images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth_router)
app.include_router(artwork_router, prefix="/api/admin/artwork", tags=["admin-artwork"])
app.include_router(validation_router, prefix="/api/admin/validation", tags=["admin-validation"])
app.include_router(publish_router, prefix="/api/admin/catalog", tags=["admin-publish"])
app.include_router(shows_router, prefix="/api/admin/shows", tags=["admin-shows"])
app.include_router(seasons_router, prefix="/api/admin/seasons", tags=["admin-seasons"])
app.include_router(episodes_router, prefix="/api/admin/episodes", tags=["admin-episodes"])
app.include_router(catalog_router, prefix="/api/v1/catalog", tags=["catalog"])

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": settings.ENVIRONMENT}