from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, JSON
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class PublishStatus(str, enum.Enum):
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

class PublishRun(Base):
    __tablename__ = "publish_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    triggered_by = Column(String, nullable=False)
    status = Column(Enum(PublishStatus), default=PublishStatus.RUNNING)
    shows_count = Column(Integer, default=0)
    episodes_count = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    extra_data = Column(JSON, default={})  # Changed from 'metadata' to 'extra_data'