"""
Configuration settings for the Insider Trading Detection Application
"""
import os
import secrets
from typing import Any, Dict, List, Optional, Union

from pydantic import AnyHttpUrl, PostgresDsn, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings
    """
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    # 60 minutes * 24 hours * 8 days = 8 days
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    # BACKEND_CORS_ORIGINS is a JSON-formatted list of origins
    # e.g: '["http://localhost", "http://localhost:4200", "http://localhost:3000"]'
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
    
    # Database configuration
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "insider_trading"
    POSTGRES_PORT: str = "5432"
    SQLALCHEMY_DATABASE_URI: Optional[PostgresDsn] = None

    @field_validator("SQLALCHEMY_DATABASE_URI", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], values: Dict[str, Any]) -> Any:
        """
        Construct database URI from components
        """
        if isinstance(v, str):
            return v
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=values.data.get("POSTGRES_USER"),
            password=values.data.get("POSTGRES_PASSWORD"),
            host=values.data.get("POSTGRES_SERVER"),
            port=values.data.get("POSTGRES_PORT"),
            path=f"/{values.data.get('POSTGRES_DB') or ''}",
        )

    # Redis configuration
    REDIS_SERVER: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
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
    ENABLE_SCHEDULED_TASKS: bool = True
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
        "env_file": ".env"
    }


settings = Settings()
