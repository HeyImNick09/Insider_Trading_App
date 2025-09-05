"""
Tests for the health check endpoint
"""
import pytest
from fastapi import status
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock

from app.core.config import settings


@pytest.mark.asyncio
async def test_health_check_healthy(client: AsyncClient):
    """Test health check endpoint when all systems are healthy"""
    # Mock the database and Redis connections to return success
    with patch('app.api.v1.endpoints.health.RedisService') as mock_redis:
        # Configure the mock
        mock_redis_instance = AsyncMock()
        mock_redis_instance.ping.return_value = True
        mock_redis.return_value = mock_redis_instance
        
        # Mock the database query execution
        with patch('app.api.v1.endpoints.health.get_db') as mock_get_db:
            mock_db = AsyncMock()
            mock_result = AsyncMock()
            mock_result.fetchone.return_value = (1,)
            mock_db.execute.return_value = mock_result
            mock_get_db.return_value = mock_db
            
            # Make request to health check endpoint
            response = await client.get(f"{settings.API_V1_STR}/health")
            
            # Assert response
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "ok"
            assert "version" in data
            assert "timestamp" in data
            assert "environment" in data
            assert data["components"]["api"]["status"] == "healthy"
            assert data["components"]["database"]["status"] == "healthy"
            assert data["components"]["redis"]["status"] == "healthy"
            assert data["components"]["database"]["error"] is None
            assert data["components"]["redis"]["error"] is None


@pytest.mark.asyncio
async def test_health_check_db_unhealthy(client: AsyncClient):
    """Test health check endpoint when database is unhealthy"""
    # Mock Redis to be healthy
    with patch('app.api.v1.endpoints.health.RedisService') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis_instance.ping.return_value = True
        mock_redis.return_value = mock_redis_instance
        
        # Mock database to be unhealthy
        with patch('app.api.v1.endpoints.health.get_db') as mock_get_db:
            mock_db = AsyncMock()
            mock_db.execute.side_effect = Exception("Database connection error")
            mock_get_db.return_value = mock_db
            
            # Make request to health check endpoint
            response = await client.get(f"{settings.API_V1_STR}/health")
            
            # Assert response
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "degraded"
            assert data["components"]["api"]["status"] == "healthy"
            assert data["components"]["database"]["status"] == "unhealthy"
            assert data["components"]["redis"]["status"] == "healthy"
            assert "Database connection error" in data["components"]["database"]["error"]


@pytest.mark.asyncio
async def test_health_check_redis_unhealthy(client: AsyncClient):
    """Test health check endpoint when Redis is unhealthy"""
    # Mock Redis to be unhealthy
    with patch('app.api.v1.endpoints.health.RedisService') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis_instance.ping.side_effect = Exception("Redis connection error")
        mock_redis.return_value = mock_redis_instance
        
        # Mock database to be healthy
        with patch('app.api.v1.endpoints.health.get_db') as mock_get_db:
            mock_db = AsyncMock()
            mock_result = AsyncMock()
            mock_result.fetchone.return_value = (1,)
            mock_db.execute.return_value = mock_result
            mock_get_db.return_value = mock_db
            
            # Make request to health check endpoint
            response = await client.get(f"{settings.API_V1_STR}/health")
            
            # Assert response
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "degraded"
            assert data["components"]["api"]["status"] == "healthy"
            assert data["components"]["database"]["status"] == "healthy"
            assert data["components"]["redis"]["status"] == "unhealthy"
            assert "Redis connection error" in data["components"]["redis"]["error"]


@pytest.mark.asyncio
async def test_health_check_all_unhealthy(client: AsyncClient):
    """Test health check endpoint when all systems are unhealthy"""
    # Mock Redis to be unhealthy
    with patch('app.api.v1.endpoints.health.RedisService') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis_instance.ping.side_effect = Exception("Redis connection error")
        mock_redis.return_value = mock_redis_instance
        
        # Mock database to be unhealthy
        with patch('app.api.v1.endpoints.health.get_db') as mock_get_db:
            mock_db = AsyncMock()
            mock_db.execute.side_effect = Exception("Database connection error")
            mock_get_db.return_value = mock_db
            
            # Make request to health check endpoint
            response = await client.get(f"{settings.API_V1_STR}/health")
            
            # Assert response
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "degraded"
            assert data["components"]["api"]["status"] == "healthy"
            assert data["components"]["database"]["status"] == "unhealthy"
            assert data["components"]["redis"]["status"] == "unhealthy"
            assert "Database connection error" in data["components"]["database"]["error"]
            assert "Redis connection error" in data["components"]["redis"]["error"]
