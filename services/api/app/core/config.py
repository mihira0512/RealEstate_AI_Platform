"""
Application Configuration
Environment-based settings management
"""
from typing import List
from functools import lru_cache

try:
    from pydantic_settings import BaseSettings
except ImportError:
    try:
        from pydantic import BaseSettings  # type: ignore
    except ImportError:
        # Fallback for environments without pydantic
        class BaseSettings:  # type: ignore
            class Config:
                env_file = ".env"


class Settings(BaseSettings):
    """Application Settings"""
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "MHPP-Upgrade"
    VERSION: str = "1.0.0"
    
    # Server
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 1
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:8000",
        "https://localhost",
    ]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "*"]
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@db:5432/mhpp"
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    REDIS_CACHE_TTL: int = 3600  # 1 hour
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Model Serving
    MODEL_CACHE_DIR: str = "/models"
    MODEL_VERSION: str = "latest"
    ENABLE_GPU: bool = False
    BATCH_SIZE: int = 32
    
    # MLflow
    MLFLOW_TRACKING_URI: str = "http://mlflow:5000"
    MLFLOW_REGISTRY_URI: str = "http://mlflow:5000"
    
    # Features
    ENABLE_AUTH: bool = True
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60  # seconds
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
