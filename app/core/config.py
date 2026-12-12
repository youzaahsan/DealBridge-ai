from typing import List, Optional
from decimal import Decimal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # General
    PROJECT_NAME: str = "DealBridge AI"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    # Security
    SECRET_KEY: str = "dealbridge-insecure-dev-secret-key-change-in-production-min32"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # Database
    DATABASE_URL: str = "sqlite:///./dealbridge.db"
    
    # Redis & Rate Limiting
    REDIS_URL: str = "redis://localhost:6379/0"
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_STORAGE_URL: Optional[str] = None

    # Rate Limiting Policies
    LOGIN_RATE_LIMIT_MAX: int = 5
    LOGIN_RATE_LIMIT_WINDOW: int = 900  # 15 minutes
    REGISTER_RATE_LIMIT_MAX: int = 5
    REGISTER_RATE_LIMIT_WINDOW: int = 3600  # 1 hour
    FORGOT_PASSWORD_RATE_LIMIT_MAX: int = 3
    FORGOT_PASSWORD_RATE_LIMIT_WINDOW: int = 900  # 15 minutes
    AI_RATE_LIMIT_MAX: int = 10
    AI_RATE_LIMIT_WINDOW: int = 60  # 1 minute
    OFFER_RATE_LIMIT_MAX: int = 10
    OFFER_RATE_LIMIT_WINDOW: int = 60  # 1 minute
    GENERAL_RATE_LIMIT_MAX: int = 60
    GENERAL_RATE_LIMIT_WINDOW: int = 60  # 1 minute
    ANONYMOUS_SEARCH_RATE_LIMIT_MAX: int = 60
    ANONYMOUS_SEARCH_RATE_LIMIT_WINDOW: int = 60  # 1 minute

    # Marketplace Commission
    MARKETPLACE_COMMISSION_RATE: Decimal = Decimal("0.03")

    # AI Configuration
    AI_ENABLED: bool = True
    AI_PROVIDER: str = "rule_based"  # "rule_based", "openai", "gemini", "mock"
    AI_API_KEY: Optional[str] = None
    AI_REQUEST_TIMEOUT: int = 10  # seconds

    # Uploads
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_BYTES: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]

    # Security Cookies
    COOKIE_NAME: str = "dealbridge_access_token"
    COOKIE_SECURE: bool = False
    COOKIE_HTTPONLY: bool = True
    COOKIE_SAMESITE: str = "lax"

    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    CORS_ORIGINS: List[str] = ["*"]

settings = Settings()
