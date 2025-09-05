"""
Rate limiting middleware for API protection
"""
import time
from typing import Callable, Dict, Optional, Tuple

from fastapi import Request, Response, HTTPException, Depends
from fastapi.security import APIKeyHeader
from starlette.status import HTTP_429_TOO_MANY_REQUESTS

from app.core.config import settings
from app.db.redis_client import get_redis_client
from app.api.deps import get_current_user


class RateLimiter:
    """
    Rate limiter implementation using Redis for storage
    """
    def __init__(self):
        self.redis_prefix = "rate_limit:"
        self.default_limit = settings.RATE_LIMIT_DEFAULT
        self.default_window = settings.RATE_LIMIT_WINDOW_SECONDS
        
        # Different rate limits for different endpoints
        self.endpoint_limits: Dict[str, Tuple[int, int]] = {
            # Format: "METHOD:path": (limit, window_seconds)
            "POST:/api/v1/ml/models/train": (5, 3600),  # 5 requests per hour for model training
            "POST:/api/v1/ml/predict/batch": (20, 60),  # 20 batch predictions per minute
            "GET:/api/v1/analytics": (100, 60),  # 100 analytics requests per minute
        }
        
        # Different rate limits for different user roles
        self.role_multipliers: Dict[str, float] = {
            "admin": 5.0,      # 5x the default limit
            "premium": 2.0,    # 2x the default limit
            "standard": 1.0,   # Standard limit
            "basic": 0.5,      # Half the default limit
        }

    async def _get_limit_and_window(self, request: Request, user_role: Optional[str] = None) -> Tuple[int, int]:
        """
        Get the rate limit and window for the current request based on endpoint and user role
        """
        endpoint_key = f"{request.method}:{request.url.path}"
        
        # Get base limit from endpoint configuration or use default
        limit, window = self.endpoint_limits.get(endpoint_key, (self.default_limit, self.default_window))
        
        # Apply role multiplier if available
        if user_role and user_role in self.role_multipliers:
            limit = int(limit * self.role_multipliers[user_role])
            
        return limit, window

    async def _get_cache_key(self, request: Request, identifier: str) -> str:
        """
        Generate a unique cache key for the rate limit
        """
        endpoint_key = f"{request.method}:{request.url.path}"
        return f"{self.redis_prefix}{identifier}:{endpoint_key}"

    async def is_rate_limited(self, request: Request, response: Response, identifier: str, 
                             user_role: Optional[str] = None) -> bool:
        """
        Check if the request is rate limited
        
        Args:
            request: The FastAPI request
            response: The FastAPI response
            identifier: Unique identifier (IP or user ID)
            user_role: User role for role-based rate limiting
            
        Returns:
            bool: True if rate limited, False otherwise
        """
        redis_client = await get_redis_client()
        
        # Get limit and window for this request
        limit, window = await self._get_limit_and_window(request, user_role)
        
        # Generate cache key
        cache_key = await self._get_cache_key(request, identifier)
        
        # Get current count
        current_count = await redis_client.get(cache_key)
        current_count = int(current_count) if current_count else 0
        
        # Check if limit exceeded
        if current_count >= limit:
            # Add rate limit headers
            response.headers["X-RateLimit-Limit"] = str(limit)
            response.headers["X-RateLimit-Remaining"] = "0"
            response.headers["X-RateLimit-Reset"] = str(await redis_client.ttl(cache_key))
            return True
        
        # Increment counter
        pipe = redis_client.pipeline()
        pipe.incr(cache_key)
        
        # Set expiry if this is the first request in the window
        if current_count == 0:
            pipe.expire(cache_key, window)
            
        await pipe.execute()
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(limit - current_count - 1)
        response.headers["X-RateLimit-Reset"] = str(await redis_client.ttl(cache_key))
        
        return False


# Create a global rate limiter instance
rate_limiter = RateLimiter()


async def ip_rate_limit(request: Request, response: Response):
    """
    Rate limiting dependency based on client IP address
    """
    # Get client IP
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
    else:
        client_ip = request.client.host if request.client else "unknown"
    
    # Check rate limit
    is_limited = await rate_limiter.is_rate_limited(request, response, client_ip)
    
    if is_limited:
        raise HTTPException(
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )


async def user_rate_limit(
    request: Request, 
    response: Response,
    current_user = Depends(get_current_user)
):
    """
    Rate limiting dependency based on authenticated user
    """
    # Use user ID as identifier and role for limit calculation
    user_id = str(current_user.id)
    user_role = current_user.role if hasattr(current_user, "role") else "standard"
    
    # Check rate limit
    is_limited = await rate_limiter.is_rate_limited(request, response, user_id, user_role)
    
    if is_limited:
        raise HTTPException(
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )


# API key rate limiting
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def api_key_rate_limit(
    request: Request, 
    response: Response,
    api_key: str = Depends(api_key_header)
):
    """
    Rate limiting dependency based on API key
    """
    if not api_key:
        # Fall back to IP-based rate limiting if no API key
        await ip_rate_limit(request, response)
        return
    
    # TODO: Implement API key validation and role lookup
    # For now, use a default role
    api_key_role = "standard"
    
    # Check rate limit
    is_limited = await rate_limiter.is_rate_limited(request, response, api_key, api_key_role)
    
    if is_limited:
        raise HTTPException(
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            detail="API rate limit exceeded. Please try again later."
        )
