"""
Tests for the metrics endpoint
"""
import pytest
import re
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from prometheus_client import Counter, Gauge, Histogram

from app.main import app
from app.api.v1.endpoints.metrics import (
    record_trade_volume,
    record_sec_filing,
    record_notification,
    update_active_users,
    update_cache_hit_ratio,
    record_db_query_latency,
)


@pytest.fixture
def test_client():
    """Fixture for test client"""
    return TestClient(app)


def test_metrics_endpoint_returns_prometheus_format(test_client):
    """Test that the metrics endpoint returns data in Prometheus format"""
    response = test_client.get("/api/v1/metrics")
    
    # Check status code
    assert response.status_code == 200
    
    # Check content type
    assert response.headers["content-type"] == "text/plain; version=0.0.4; charset=utf-8"
    
    # Check that the response contains Prometheus-formatted metrics
    content = response.text
    
    # Check for common Prometheus metric patterns
    assert re.search(r'# HELP', content) is not None
    assert re.search(r'# TYPE', content) is not None
    
    # Check for specific metrics we expect to see
    assert re.search(r'http_requests_total', content) is not None
    assert re.search(r'http_request_duration_seconds', content) is not None


@patch('prometheus_client.Counter')
def test_record_trade_volume(mock_counter):
    """Test recording trade volume metrics"""
    # Setup mock counter
    mock_counter_instance = MagicMock()
    mock_counter.return_value = mock_counter_instance
    mock_counter_instance.labels.return_value = mock_counter_instance
    
    # Call the function
    record_trade_volume("technology", "buy", 1000.0)
    
    # Verify the counter was incremented with the correct labels and value
    mock_counter_instance.labels.assert_called_once_with(sector="technology", transaction_type="buy")
    mock_counter_instance.inc.assert_called_once_with(1000.0)


@patch('prometheus_client.Counter')
def test_record_sec_filing(mock_counter):
    """Test recording SEC filing metrics"""
    # Setup mock counter
    mock_counter_instance = MagicMock()
    mock_counter.return_value = mock_counter_instance
    mock_counter_instance.labels.return_value = mock_counter_instance
    
    # Call the function
    record_sec_filing("form4", "technology")
    
    # Verify the counter was incremented with the correct labels
    mock_counter_instance.labels.assert_called_once_with(form_type="form4", sector="technology")
    mock_counter_instance.inc.assert_called_once()


@patch('prometheus_client.Counter')
def test_record_notification(mock_counter):
    """Test recording notification metrics"""
    # Setup mock counter
    mock_counter_instance = MagicMock()
    mock_counter.return_value = mock_counter_instance
    mock_counter_instance.labels.return_value = mock_counter_instance
    
    # Call the function
    record_notification("email", "sent")
    
    # Verify the counter was incremented with the correct labels
    mock_counter_instance.labels.assert_called_once_with(type="email", status="sent")
    mock_counter_instance.inc.assert_called_once()


@patch('prometheus_client.Gauge')
def test_update_active_users(mock_gauge):
    """Test updating active users gauge"""
    # Setup mock gauge
    mock_gauge_instance = MagicMock()
    mock_gauge.return_value = mock_gauge_instance
    
    # Call the function
    update_active_users(42)
    
    # Verify the gauge was set with the correct value
    mock_gauge_instance.set.assert_called_once_with(42)


@patch('prometheus_client.Gauge')
def test_update_cache_hit_ratio(mock_gauge):
    """Test updating cache hit ratio gauge"""
    # Setup mock gauge
    mock_gauge_instance = MagicMock()
    mock_gauge.return_value = mock_gauge_instance
    
    # Call the function
    update_cache_hit_ratio(0.75)
    
    # Verify the gauge was set with the correct value
    mock_gauge_instance.set.assert_called_once_with(0.75)


@patch('prometheus_client.Histogram')
def test_record_db_query_latency(mock_histogram):
    """Test recording database query latency"""
    # Setup mock histogram
    mock_histogram_instance = MagicMock()
    mock_histogram.return_value = mock_histogram_instance
    mock_histogram_instance.labels.return_value = mock_histogram_instance
    
    # Call the function
    record_db_query_latency("select", 0.1)
    
    # Verify the histogram was observed with the correct labels and value
    mock_histogram_instance.labels.assert_called_once_with(query_type="select")
    mock_histogram_instance.observe.assert_called_once_with(0.1)


@pytest.mark.parametrize(
    "metric_name,expected_type",
    [
        ("http_requests_total", "counter"),
        ("http_request_duration_seconds", "histogram"),
        ("http_requests_in_progress", "gauge"),
        ("db_query_latency_seconds", "histogram"),
        ("insider_trade_volume", "counter"),
        ("sec_filings_total", "counter"),
        ("notifications_total", "counter"),
        ("active_users", "gauge"),
        ("cache_hit_ratio", "gauge"),
    ],
)
def test_metrics_endpoint_contains_expected_metrics(test_client, metric_name, expected_type):
    """Test that the metrics endpoint contains all expected metrics with correct types"""
    response = test_client.get("/api/v1/metrics")
    
    # Check status code
    assert response.status_code == 200
    
    # Check that the metric exists and has the correct type
    content = response.text
    pattern = rf'# TYPE {metric_name} {expected_type}'
    assert re.search(pattern, content) is not None, f"Metric {metric_name} of type {expected_type} not found"


def test_metrics_endpoint_after_http_request(test_client):
    """Test that HTTP metrics are updated after making a request"""
    # Make a request to another endpoint to trigger metrics collection
    test_client.get("/")
    
    # Then check the metrics
    response = test_client.get("/api/v1/metrics")
    content = response.text
    
    # Check that http_requests_total has been incremented for the root endpoint
    assert re.search(r'http_requests_total{.*endpoint="/".*} [1-9]', content) is not None
    
    # Check that request duration has been recorded
    assert re.search(r'http_request_duration_seconds_count{.*endpoint="/".*} [1-9]', content) is not None
