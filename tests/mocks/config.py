"""
Mock configuration for testing
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Mock settings for testing"""
    PROJECT_NAME: str = "Insider Trading App"
    API_V1_STR: str = "/api/v1"
    VERSION: str = "0.1.0"
    ENVIRONMENT: str = "test"
    
    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "insider_trading_test"
    POSTGRES_PORT: str = "5432"
    DATABASE_URI: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/insider_trading_test"
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    
    # SEC API
    SEC_API_KEY: str = "test_key"
    SEC_API_BASE_URL: str = "https://api.sec-api.io"
    
    # Monitoring
    METRICS_NAMESPACE: str = "insider_trading"
    ENABLE_METRICS: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
