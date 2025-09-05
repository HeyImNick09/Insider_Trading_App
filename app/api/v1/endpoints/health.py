from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.config import settings
from app.services.redis_service import RedisService

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK, response_model=Dict[str, Any])
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Health check endpoint for monitoring application status.
    
    Checks:
    - API availability
    - Database connection
    - Redis connection
    - System information
    
    Returns:
        Dict with health status information
    """
    start_time = datetime.now()
    
    # Check database connection
    db_status = "healthy"
    db_error = None
    try:
        # Simple query to check database connection
        result = await db.execute("SELECT 1")
        await result.fetchone()
    except Exception as e:
        db_status = "unhealthy"
        db_error = str(e)
    
    # Check Redis connection
    redis_status = "healthy"
    redis_error = None
    try:
        redis = RedisService()
        await redis.ping()
    except Exception as e:
        redis_status = "unhealthy"
        redis_error = str(e)
    
    # Calculate response time
    response_time = (datetime.now() - start_time).total_seconds()
    
    return {
        "status": "ok" if db_status == "healthy" and redis_status == "healthy" else "degraded",
        "timestamp": datetime.now().isoformat(),
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "components": {
            "api": {
                "status": "healthy",
                "response_time_seconds": response_time
            },
            "database": {
                "status": db_status,
                "error": db_error
            },
            "redis": {
                "status": redis_status,
                "error": redis_error
            }
        },
        "uptime": get_uptime()
    }


def get_uptime() -> str:
    """Get application uptime from /proc/uptime or return unknown if not available"""
    try:
        with open("/proc/uptime", "r") as f:
            uptime_seconds = float(f.readline().split()[0])
            
        days, remainder = divmod(uptime_seconds, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        return f"{int(days)}d {int(hours)}h {int(minutes)}m {int(seconds)}s"
    except:
        return "unknown"
