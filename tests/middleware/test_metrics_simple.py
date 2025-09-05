"""
Simplified tests for the metrics middleware
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.middleware.metrics_middleware import PrometheusMiddleware, setup_metrics


def create_test_app():
    """Create a test FastAPI application with metrics middleware"""
    app = FastAPI()
    setup_metrics(app)
    
    @app.get("/test")
    async def test_endpoint():
        return {"message": "test"}
    
    @app.get("/error")
    async def error_endpoint():
        raise ValueError("Test error")
    
    return app


@pytest.fixture
def test_client():
    """Fixture for test client"""
    app = create_test_app()
    return TestClient(app)


def test_metrics_middleware_successful_request(test_client):
    """Test metrics middleware with successful request"""
    with patch('app.api.v1.endpoints.metrics.record_request_start') as mock_start, \
         patch('app.api.v1.endpoints.metrics.record_request_end') as mock_end:
        
        # Make request
        response = test_client.get("/test")
        
        # Assert response
        assert response.status_code == 200
        assert response.json() == {"message": "test"}
        
        # Assert metrics recording
        mock_start.assert_called_once()
        mock_end.assert_called_once()


def test_prometheus_middleware_skip_metrics_endpoint():
    """Test metrics middleware skips the metrics endpoint itself"""
    # Create a mock request for the metrics endpoint
    request = MagicMock(spec=Request)
    request.method = "GET"
    request.url.path = "/api/v1/metrics"
    
    # Create a mock response
    response = MagicMock()
    
    # Create a mock call_next function
    async def mock_call_next(request):
        return response
    
    # Create the middleware
    middleware = PrometheusMiddleware(FastAPI())
    
    # Mock the record functions
    with patch('app.api.v1.endpoints.metrics.record_request_start') as mock_start, \
         patch('app.api.v1.endpoints.metrics.record_request_end') as mock_end:
        
        # Run the middleware
        import asyncio
        result = asyncio.run(middleware.dispatch(request, mock_call_next))
        
        # Assert that the metrics functions were not called
        mock_start.assert_not_called()
        mock_end.assert_not_called()
        
        # Assert that the response was returned
        assert result == response
