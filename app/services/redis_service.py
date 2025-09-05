import redis.asyncio as redis
from typing import Optional, Any, Dict

from app.core.config import settings


class RedisService:
    """Service for interacting with Redis cache"""

    def __init__(self):
        """Initialize Redis connection pool"""
        self.redis_url = f"redis://{settings.REDIS_SERVER}:{settings.REDIS_PORT}"
        if hasattr(settings, "REDIS_PASSWORD") and settings.REDIS_PASSWORD:
            self.redis_url = f"redis://:{settings.REDIS_PASSWORD}@{settings.REDIS_SERVER}:{settings.REDIS_PORT}"
        
        self.redis_pool = redis.ConnectionPool.from_url(
            self.redis_url,
            decode_responses=True
        )
        self.redis = redis.Redis.from_pool(self.redis_pool)

    async def ping(self) -> bool:
        """Test Redis connection"""
        return await self.redis.ping()

    async def get(self, key: str) -> Optional[str]:
        """Get value from Redis by key"""
        return await self.redis.get(key)

    async def set(self, key: str, value: str, expire: int = None) -> bool:
        """Set value in Redis with optional expiration time in seconds"""
        return await self.redis.set(key, value, ex=expire)

    async def delete(self, key: str) -> int:
        """Delete key from Redis"""
        return await self.redis.delete(key)

    async def exists(self, key: str) -> bool:
        """Check if key exists in Redis"""
        return await self.redis.exists(key) > 0

    async def hash_get_all(self, key: str) -> Dict[str, Any]:
        """Get all fields and values in a hash"""
        return await self.redis.hgetall(key)

    async def hash_set(self, key: str, field: str, value: Any) -> int:
        """Set field in a hash to value"""
        return await self.redis.hset(key, field, value)

    async def hash_get(self, key: str, field: str) -> Optional[str]:
        """Get value of field in hash"""
        return await self.redis.hget(key, field)

    async def hash_delete(self, key: str, field: str) -> int:
        """Delete field from hash"""
        return await self.redis.hdel(key, field)

    async def close(self) -> None:
        """Close Redis connection"""
        await self.redis.close()
