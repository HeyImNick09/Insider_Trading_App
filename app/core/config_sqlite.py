"""
Configuration settings for the Insider Trading Detection Application with SQLite support
"""
import os
import secrets
from typing import Any, Dict, List, Optional, Union

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings with SQLite support
    """
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    # 60 minutes * 24 hours * 8 days = 8 days
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    # BACKEND_CORS_ORIGINS is a JSON-formatted list of origins
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8080",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        """
        Parse CORS origins from string or list
        """
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    PROJECT_NAME: str = "Insider Trading Detection"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    
    # Database configuration - SQLite by default
    USE_SQLITE: bool = os.environ.get("USE_SQLITE", "false").lower() == "true"
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite:///./insider_trading.db")
    SQLALCHEMY_DATABASE_URI: str = DATABASE_URL
    
    # Redis configuration
    REDIS_SERVER: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    DISABLE_REDIS: bool = os.environ.get("DISABLE_REDIS", "false").lower() == "true"
    
    # SEC API configuration
    SEC_API_EMAIL: str = "your.email@example.com"
    SEC_API_USER_AGENT: str = "Insider Trading Detection App 1.0.0"
    
    # Email notification settings
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = 587
    SMTP_HOST: Optional[str] = "smtp.gmail.com"
    SMTP_USER: Optional[str] = ""
    SMTP_PASSWORD: Optional[str] = ""
    EMAILS_FROM_EMAIL: Optional[str] = ""
    EMAILS_FROM_NAME: Optional[str] = ""
    
    # Scheduler settings
    ENABLE_SCHEDULED_TASKS: bool = not os.environ.get("DISABLE_SCHEDULED_TASKS", "false").lower() == "true"
    NOTIFICATION_PROCESSING_INTERVAL_MINUTES: int = 60

    # Rate limiting settings
    RATE_LIMIT_DEFAULT: int = 60  # Default requests per minute
    RATE_LIMIT_WINDOW_SECONDS: int = 60  # Default window in seconds
    RATE_LIMIT_ENABLED: bool = True  # Enable/disable rate limiting
    
    # Encryption settings
    ENCRYPTION_KEY: str = os.environ.get("ENCRYPTION_KEY", secrets.token_hex(32))
    ENCRYPTION_SALT: str = os.environ.get("ENCRYPTION_SALT", secrets.token_hex(16))

    # First superuser
    FIRST_SUPERUSER_EMAIL: Optional[str] = "admin@example.com"
    FIRST_SUPERUSER_PASSWORD: Optional[str] = "admin"

    model_config = {
        "case_sensitive": True,
        "env_file": ".env",
        "extra": "ignore"
    }


settings = Settings()
