"""
Application configuration management
"""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Project
    PROJECT_NAME: str = "Document Fraud Detection System"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/fraud_detection"
    
    # JWT
    JWT_SECRET_KEY: str = "your-secret-key-here-use-openssl-rand-hex-32"
    JWT_REFRESH_SECRET_KEY: str = "another-secret-key-here"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    FILE_ENCRYPTION_KEY: str = "file-encryption-key-here"
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    AUTH_RATE_LIMIT_PER_MINUTE: int = 5
    UPLOAD_RATE_LIMIT_PER_MINUTE: int = 10
    
    # Session
    SESSION_TIMEOUT_MINUTES: int = 60
    
    # Risk Engine Configuration
    RISK_WEIGHT_OCR: float = 0.15
    RISK_WEIGHT_VALIDATION: float = 0.30
    RISK_WEIGHT_TAMPERING: float = 0.35
    RISK_WEIGHT_FACE: float = 0.15
    RISK_WEIGHT_IMAGE_QUALITY: float = 0.05
    
    # Data Retention
    DOCUMENT_RETENTION_DAYS: int = 90
    AUDIT_LOG_RETENTION_DAYS: int = 365
    REFERENCE_IMAGE_RETENTION_HOURS: int = 1
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    
    Returns:
        Settings: Application settings
    """
    return Settings()


# Global settings instance
settings = get_settings()
