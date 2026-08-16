from pydantic_settings import BaseSettings
from typing import List, Optional
import json
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./peblo.db"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    STORAGE_TYPE: str = "local"
    LOCAL_STORAGE_PATH: str = "./uploads"
    
    R2_ACCESS_KEY_ID: Optional[str] = ""
    R2_SECRET_ACCESS_KEY: Optional[str] = ""
    R2_BUCKET_NAME: Optional[str] = ""
    R2_ENDPOINT_URL: Optional[str] = ""
    
    CORS_ORIGINS: str = '["http://localhost:3000","http://localhost:3001","http://localhost:3002"]'
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    @property
    def CORS_ORIGINS_LIST(self) -> List[str]:
        try:
            return json.loads(self.CORS_ORIGINS)
        except:
            return ["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()