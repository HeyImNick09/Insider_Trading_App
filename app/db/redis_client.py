"""
Redis client for caching and rate limiting
"""
import logging
from typing import Optional

import redis.asyncio as redis
from fastapi import Depends

from app.core.config import settings

logger = logging.getLogger(__name__)

# Global Redis client instance
_redis_client: Optional[redis.Redis] = None


async def init_redis_pool() -> redis.Redis:
    """
    Initialize Redis connection pool
    """
    global _redis_client
    
    if _redis_client is not None:
        return _redis_client
    
    try:
        redis_url = f"redis://"
        
        # Add password if configured
        if settings.REDIS_PASSWORD:
            redis_url += f":{settings.REDIS_PASSWORD}@"
            
        # Add host and port
        redis_url += f"{settings.REDIS_SERVER}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
        
        # Create Redis client
        _redis_client = redis.from_url(
            redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        
        # Test connection
        await _redis_client.ping()
        logger.info("Successfully connected to Redis")
        
        return _redis_client
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        raise


async def get_redis_client() -> redis.Redis:
    """
    Get Redis client instance
    """
    global _redis_client
    
    if _redis_client is None:
        _redis_client = await init_redis_pool()
        
    return _redis_client


async def close_redis_connection():
    """
    Close Redis connection
    """
    global _redis_client
    
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
        logger.info("Redis connection closed")
