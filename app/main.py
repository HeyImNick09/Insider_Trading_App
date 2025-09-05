"""
Insider Trading Detection Application - Main Application Entry Point
"""
import logging
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.middleware.auth import AuthMiddleware
from app.middleware.audit import AuditMiddleware
from app.middleware.error import ErrorHandlingMiddleware
from app.api.api import api_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.metrics import router as metrics_router
from app.core.config import settings
from app.core.scheduler import start_scheduler
from app.db.session import create_db_and_tables
from app.db.redis_client import init_redis_pool, close_redis_connection
from app.middleware.metrics_middleware import setup_metrics
from app.middleware.rate_limiter import ip_rate_limit, user_rate_limit, api_key_rate_limit
from app.core.logging import AuditMiddleware
from app.core.monitoring import monitoring_service
from app.core.market_data_service import market_data_service
from app.core.market_data_cache import market_data_cache

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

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

# Setup metrics middleware
setup_metrics(app)

# Setup audit middleware
app.add_middleware(AuditMiddleware)

# Setup error handling middleware
app.add_middleware(ErrorHandlingMiddleware)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Include monitoring endpoints
app.include_router(health_router, prefix=f"{settings.API_V1_STR}")
app.include_router(metrics_router, prefix=f"{settings.API_V1_STR}")


@app.on_event("startup")
async def startup_event():
    """
    Initialize application on startup
    """
    logger.info("Starting up application...")
    await create_db_and_tables()
    
    # Initialize Redis connection
    logger.info("Initializing Redis connection...")
    await init_redis_pool()
    
    # Start the notification scheduler
    if settings.ENABLE_SCHEDULED_TASKS:
        logger.info("Starting notification scheduler...")
        start_scheduler()
        
    # Start the monitoring service
    logger.info("Starting monitoring service...")
    await monitoring_service.start()
    
    # Initialize market data cache
    logger.info("Initializing market data cache...")
    await market_data_cache.initialize()
    
    # Start market data service
    logger.info("Starting market data service...")
    await market_data_service.initialize()


@app.on_event("shutdown")
async def shutdown_event():
    """
    Clean up resources on shutdown
    """
    logger.info("Shutting down application...")
    
    # Close Redis connection
    logger.info("Closing Redis connection...")
    await close_redis_connection()
    
    # Stop the monitoring service
    logger.info("Stopping monitoring service...")
    await monitoring_service.stop()
    
    # Stop market data service
    logger.info("Stopping market data service...")
    await market_data_service.shutdown()


@app.get("/")
async def root():
    """
    Root endpoint - redirects to API documentation
    """
    return {
        "status": "online",
        "message": "Insider Trading Detection API is running",
        "version": settings.VERSION,
        "documentation": f"{settings.API_V1_STR}/docs",
    }
