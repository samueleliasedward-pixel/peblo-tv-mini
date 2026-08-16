from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum
from datetime import datetime

class ArtworkType(str, enum.Enum):
    POSTER = "poster"
    BANNER = "banner"
    THUMBNAIL = "thumbnail"

class Artwork(Base):
    __tablename__ = "artwork"
    
    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id", ondelete="CASCADE"), nullable=False)
    type = Column(Enum(ArtworkType), nullable=False)
    file_path = Column(String, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    size_bytes = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())
    
    episode = relationship("Episode", back_populates="artwork")
    
    __table_args__ = (UniqueConstraint('episode_id', 'type', name='uq_episode_artwork_type'),)