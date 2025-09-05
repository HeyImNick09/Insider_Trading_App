"""
Mock client for testing API endpoints
"""
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import AsyncClient
import pytest
from typing import AsyncGenerator, Dict, Any

from tests.mocks.config import settings


def create_test_app() -> FastAPI:
    """Create a test FastAPI application"""
    from fastapi import FastAPI
    
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="API for Insider Trading Detection and Analysis",
    )
    
    # Add test routes
    @app.get("/api/v1/health")
    async def health_check():
        """Mock health check endpoint"""
        return {
            "status": "ok",
            "version": settings.VERSION,
            "timestamp": "2025-08-25T22:00:00Z",
            "environment": settings.ENVIRONMENT,
            "components": {
                "api": {
                    "status": "healthy",
                    "error": None
                },
                "database": {
                    "status": "healthy",
                    "error": None
                },
                "redis": {
                    "status": "healthy",
                    "error": None
                }
            }
        }
    
    @app.get("/api/v1/metrics")
    async def metrics():
        """Mock metrics endpoint"""
        return {
            "metrics": {
                "requests_total": 100,
                "requests_by_path": {
                    "/api/v1/health": 50,
                    "/api/v1/metrics": 30,
                    "/api/v1/trades": 20
                },
                "response_time_ms": {
                    "avg": 45.5,
                    "p95": 120.3,
                    "p99": 200.1
                }
            }
        }
    
    return app


@pytest.fixture
def app() -> FastAPI:
    """Fixture for creating a test FastAPI application"""
    return create_test_app()


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    """Fixture for creating a test client"""
    return TestClient(app)


@pytest.fixture
async def async_client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    """Fixture for creating an async test client"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
