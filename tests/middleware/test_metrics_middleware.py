"""
Tests for the metrics middleware
"""
import pytest
import time
from unittest.mock import patch, AsyncMock, MagicMock
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient
from starlette.responses import JSONResponse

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
def test_app():
    """Fixture for test app with metrics middleware"""
    return create_test_app()


@pytest.fixture
def test_client(test_app):
    """Fixture for test client"""
    return TestClient(test_app)


def test_metrics_middleware_successful_request(test_client):
    """Test metrics middleware with successful request"""
    with patch('app.middleware.metrics_middleware.record_request_start') as mock_start, \
         patch('app.middleware.metrics_middleware.record_request_end') as mock_end:
        
        # Make request
        response = test_client.get("/test")
        
        # Assert response
        assert response.status_code == 200
        assert response.json() == {"message": "test"}
        
        # Assert metrics recording
        mock_start.assert_called_once_with(method="GET", endpoint="/test")
        mock_end.assert_called_once()
        args, kwargs = mock_end.call_args
        assert kwargs["method"] == "GET"
        assert kwargs["endpoint"] == "/test"
        assert kwargs["status_code"] == 200
        assert isinstance(kwargs["duration"], float)


def test_metrics_middleware_error_request(test_client):
    """Test metrics middleware with error request"""
    with patch('app.middleware.metrics_middleware.record_request_start') as mock_start, \
         patch('app.middleware.metrics_middleware.record_request_end') as mock_end:
        
        # Make request that will raise an error
        try:
            test_client.get("/error")
        except ValueError:
            pass
        
        # Assert metrics recording
        mock_start.assert_called_once_with(method="GET", endpoint="/error")
        mock_end.assert_called_once()
        args, kwargs = mock_end.call_args
        assert kwargs["method"] == "GET"
        assert kwargs["endpoint"] == "/error"
        assert kwargs["status_code"] == 500
        assert isinstance(kwargs["duration"], float)


def test_metrics_middleware_skip_metrics_endpoint():
    """Test metrics middleware skips the metrics endpoint itself"""
    # Create a mock request for the metrics endpoint
    request = MagicMock(spec=Request)
    request.method = "GET"
    request.url.path = "/api/v1/metrics"
    
    # Create a mock response
    response = MagicMock(spec=Response)
    
    # Create a mock call_next function
    async def mock_call_next(request):
        return response
    
    # Create the middleware
    middleware = PrometheusMiddleware(FastAPI())
    
    # Mock the record functions
    with patch('app.middleware.metrics_middleware.record_request_start') as mock_start, \
         patch('app.middleware.metrics_middleware.record_request_end') as mock_end:
        
        # Run the middleware
        import asyncio
        result = asyncio.run(middleware.dispatch(request, mock_call_next))
        
        # Assert that the metrics functions were not called
        mock_start.assert_not_called()
        mock_end.assert_not_called()
        
        # Assert that the response was returned
        assert result == response


@pytest.mark.asyncio
async def test_prometheus_middleware_exception_handling():
    """Test that the middleware handles exceptions correctly"""
    # Create a mock request
    request = MagicMock(spec=Request)
    request.method = "GET"
    request.url.path = "/test"
    
    # Create a mock call_next function that raises an exception
    async def mock_call_next(request):
        raise ValueError("Test error")
    
    # Create the middleware
    middleware = PrometheusMiddleware(FastAPI())
    
    # Mock the record functions
    with patch('app.middleware.metrics_middleware.record_request_start') as mock_start, \
         patch('app.middleware.metrics_middleware.record_request_end') as mock_end:
        
        # Run the middleware and expect an exception
        with pytest.raises(ValueError):
            await middleware.dispatch(request, mock_call_next)
        
        # Assert that the metrics functions were called
        mock_start.assert_called_once_with(method="GET", endpoint="/test")
        mock_end.assert_called_once()
        args, kwargs = mock_end.call_args
        assert kwargs["method"] == "GET"
        assert kwargs["endpoint"] == "/test"
        assert kwargs["status_code"] == 500
        assert isinstance(kwargs["duration"], float)
