"""
Standalone health endpoint tests that don't depend on SQLAlchemy
"""
import sys
import os
import pytest
from fastapi import status
from httpx import AsyncClient

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import mock modules
from tests.mocks.client import app, client, async_client
from tests.mocks.config import settings


@pytest.mark.asyncio
async def test_health_check_healthy(async_client: AsyncClient):
    """Test health check endpoint when all systems are healthy"""
    # Make request to health check endpoint
    response = await async_client.get(f"{settings.API_V1_STR}/health")
    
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
async def test_metrics_endpoint(async_client: AsyncClient):
    """Test metrics endpoint"""
    # Make request to metrics endpoint
    response = await async_client.get(f"{settings.API_V1_STR}/metrics")
    
    # Assert response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "metrics" in data
    assert "requests_total" in data["metrics"]
    assert "requests_by_path" in data["metrics"]
    assert "response_time_ms" in data["metrics"]
