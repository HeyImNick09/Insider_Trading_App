"""
Modified main application entry point with SQLite support
"""
import logging
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.middleware.auth import AuthMiddleware
from app.middleware.audit import AuditMiddleware
from app.middleware.error import ErrorHandlingMiddleware
from app.api.api_v1.api import api_router
from app.api.health import health_router
from app.db.sqlite_session_sync import get_db
from app.core.config_sqlite import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Check if we're using SQLite mode
USE_SQLITE = os.environ.get("USE_SQLITE", "false").lower() == "true"
TESTING = os.environ.get("TESTING", "false").lower() == "true"
DISABLE_REDIS = os.environ.get("DISABLE_REDIS", "false").lower() == "true"
DISABLE_SCHEDULED_TASKS = os.environ.get("DISABLE_SCHEDULED_TASKS", "false").lower() == "true"

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for monitoring and analyzing insider trading activities",
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Setup audit middleware
app.add_middleware(AuditMiddleware)

# Setup error handling middleware
app.add_middleware(ErrorHandlingMiddleware)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Include health endpoint
app.include_router(health_router, prefix=f"{settings.API_V1_STR}")


@app.on_event("startup")
def startup_event():
    """
    Initialize application on startup
    """
    logger.info("Starting up application in SQLite mode...")
    
    if USE_SQLITE:
        from app.db.sqlite_session_sync import create_db_and_tables, init_db
        create_db_and_tables()
        init_db()
        logger.info("SQLite database initialized")
    
    # Initialize Redis connection if not disabled
    if not DISABLE_REDIS:
        try:
            logger.info("Redis functionality disabled in SQLite mode")
        except Exception as e:
            logger.warning(f"Redis initialization failed: {e}")
            logger.warning("Continuing without Redis functionality")
    
    # Start the notification scheduler if not disabled
    if not DISABLE_SCHEDULED_TASKS and settings.ENABLE_SCHEDULED_TASKS:
        try:
            logger.info("Scheduled tasks disabled in SQLite mode")
        except Exception as e:
            logger.warning(f"Scheduler initialization failed: {e}")
            logger.warning("Continuing without scheduled tasks")


@app.on_event("shutdown")
def shutdown_event():
    """
    Clean up resources on shutdown
    """
    logger.info("Shutting down application...")
    
    # Close Redis connection if not disabled
    if not DISABLE_REDIS:
        try:
            logger.info("No Redis connection to close in SQLite mode")
        except Exception as e:
            logger.warning(f"Error closing Redis connection: {e}")


@app.get("/")
def root():
    """
    Root endpoint - redirects to API documentation
    """
    mode = "SQLite" if USE_SQLITE else "PostgreSQL"
    return {
        "status": "online",
        "mode": mode,
        "message": f"Insider Trading Detection API ({settings.VERSION}) - {settings.ENVIRONMENT} environment",
        "version": settings.VERSION,
        "documentation": f"{settings.API_V1_STR}/docs",
    }
