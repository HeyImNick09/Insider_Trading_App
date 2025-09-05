"""
Tests for the metrics endpoint
"""
import pytest
from fastapi import status
from httpx import AsyncClient
from unittest.mock import patch, MagicMock

from app.core.config import settings
from app.api.v1.endpoints.metrics import (
    REQUEST_COUNT,
    REQUEST_LATENCY,
    ACTIVE_REQUESTS,
    DB_QUERY_LATENCY,
    TRADE_VOLUME,
    FILING_COUNT,
    NOTIFICATION_COUNT,
    ACTIVE_USERS,
    CACHE_HIT_RATIO,
)


@pytest.mark.asyncio
async def test_metrics_endpoint(client: AsyncClient):
    """Test metrics endpoint returns Prometheus metrics"""
    # Make request to metrics endpoint
    response = await client.get(f"{settings.API_V1_STR}/metrics")
    
    # Assert response
    assert response.status_code == status.HTTP_200_OK
    assert "text/plain" in response.headers["content-type"]
    
    # Check that the response contains Prometheus metrics format
    content = response.text
    assert "# HELP" in content
    assert "# TYPE" in content


@pytest.mark.asyncio
async def test_record_request_metrics():
    """Test request metrics recording functions"""
    # Mock the metrics to avoid affecting other tests
    with patch('app.api.v1.endpoints.metrics.REQUEST_COUNT') as mock_count, \
         patch('app.api.v1.endpoints.metrics.REQUEST_LATENCY') as mock_latency, \
         patch('app.api.v1.endpoints.metrics.ACTIVE_REQUESTS') as mock_active:
        
        # Setup mocks
        mock_count.labels.return_value = MagicMock()
        mock_latency.labels.return_value = MagicMock()
        mock_active.labels.return_value = MagicMock()
        
        # Import the functions after mocking
        from app.api.v1.endpoints.metrics import record_request_start, record_request_end
        
        # Test recording request start
        record_request_start("GET", "/test")
        mock_active.labels.assert_called_once_with(method="GET", endpoint="/test")
        mock_active.labels.return_value.inc.assert_called_once()
        
        # Reset mocks
        mock_count.labels.reset_mock()
        mock_latency.labels.reset_mock()
        mock_active.labels.reset_mock()
        
        # Test recording request end
        record_request_end("GET", "/test", 200, 0.1)
        mock_count.labels.assert_called_once_with(method="GET", endpoint="/test", status_code=200)
        mock_count.labels.return_value.inc.assert_called_once()
        mock_latency.labels.assert_called_once_with(method="GET", endpoint="/test")
        mock_latency.labels.return_value.observe.assert_called_once_with(0.1)
        mock_active.labels.assert_called_once_with(method="GET", endpoint="/test")
        mock_active.labels.return_value.dec.assert_called_once()


@pytest.mark.asyncio
async def test_record_db_query_metrics():
    """Test database query metrics recording function"""
    # Mock the metrics
    with patch('app.api.v1.endpoints.metrics.DB_QUERY_LATENCY') as mock_latency:
        # Setup mock
        mock_latency.labels.return_value = MagicMock()
        
        # Import the function after mocking
        from app.api.v1.endpoints.metrics import record_db_query
        
        # Test recording database query
        record_db_query("SELECT", "users", 0.05)
        mock_latency.labels.assert_called_once_with(operation="SELECT", table="users")
        mock_latency.labels.return_value.observe.assert_called_once_with(0.05)


@pytest.mark.asyncio
async def test_record_trade_metrics():
    """Test trade metrics recording function"""
    # Mock the metrics
    with patch('app.api.v1.endpoints.metrics.TRADE_VOLUME') as mock_volume:
        # Setup mock
        mock_volume.labels.return_value = MagicMock()
        
        # Import the function after mocking
        from app.api.v1.endpoints.metrics import record_trade
        
        # Test recording trade
        record_trade("Technology", "BUY", 1000.0)
        mock_volume.labels.assert_called_once_with(sector="Technology", transaction_type="BUY")
        mock_volume.labels.return_value.inc.assert_called_once_with(1000.0)


@pytest.mark.asyncio
async def test_record_filing_metrics():
    """Test filing metrics recording function"""
    # Mock the metrics
    with patch('app.api.v1.endpoints.metrics.FILING_COUNT') as mock_count:
        # Setup mock
        mock_count.labels.return_value = MagicMock()
        
        # Import the function after mocking
        from app.api.v1.endpoints.metrics import record_filing
        
        # Test recording filing
        record_filing("FORM4")
        mock_count.labels.assert_called_once_with(form_type="FORM4")
        mock_count.labels.return_value.inc.assert_called_once()


@pytest.mark.asyncio
async def test_record_notification_metrics():
    """Test notification metrics recording function"""
    # Mock the metrics
    with patch('app.api.v1.endpoints.metrics.NOTIFICATION_COUNT') as mock_count:
        # Setup mock
        mock_count.labels.return_value = MagicMock()
        
        # Import the function after mocking
        from app.api.v1.endpoints.metrics import record_notification
        
        # Test recording notification
        record_notification("email", "success")
        mock_count.labels.assert_called_once_with(type="email", status="success")
        mock_count.labels.return_value.inc.assert_called_once()


@pytest.mark.asyncio
async def test_set_active_users_metrics():
    """Test active users metrics setting function"""
    # Mock the metrics
    with patch('app.api.v1.endpoints.metrics.ACTIVE_USERS') as mock_gauge:
        # Import the function after mocking
        from app.api.v1.endpoints.metrics import set_active_users
        
        # Test setting active users
        set_active_users(10)
        mock_gauge.set.assert_called_once_with(10)


@pytest.mark.asyncio
async def test_set_cache_hit_ratio_metrics():
    """Test cache hit ratio metrics setting function"""
    # Mock the metrics
    with patch('app.api.v1.endpoints.metrics.CACHE_HIT_RATIO') as mock_gauge:
        # Setup mock
        mock_gauge.labels.return_value = MagicMock()
        
        # Import the function after mocking
        from app.api.v1.endpoints.metrics import set_cache_hit_ratio
        
        # Test setting cache hit ratio
        set_cache_hit_ratio("redis", 0.85)
        mock_gauge.labels.assert_called_once_with(cache_type="redis")
        mock_gauge.labels.return_value.set.assert_called_once_with(0.85)
