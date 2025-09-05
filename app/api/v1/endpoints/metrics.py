from fastapi import APIRouter, Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

# Create router
router = APIRouter()

# Define metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests count",
    ["method", "endpoint", "status_code"],
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
)

ACTIVE_REQUESTS = Gauge(
    "http_requests_active",
    "Active HTTP requests",
    ["method", "endpoint"],
)

DB_QUERY_LATENCY = Histogram(
    "db_query_duration_seconds",
    "Database query latency in seconds",
    ["operation", "table"],
)

TRADE_VOLUME = Counter(
    "insider_trades_volume_total",
    "Total volume of insider trades processed",
    ["sector", "transaction_type"],
)

FILING_COUNT = Counter(
    "sec_filings_total",
    "Total SEC filings processed",
    ["form_type"],
)

NOTIFICATION_COUNT = Counter(
    "notifications_sent_total",
    "Total notifications sent",
    ["type", "status"],
)

ACTIVE_USERS = Gauge(
    "active_users",
    "Number of active users",
)

CACHE_HIT_RATIO = Gauge(
    "cache_hit_ratio",
    "Cache hit ratio",
    ["cache_type"],
)


@router.get("/metrics", include_in_schema=False)
async def metrics():
    """
    Endpoint that exposes Prometheus metrics.
    This endpoint is used by Prometheus to scrape metrics from the application.
    """
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


# Helper functions to record metrics

def record_request_start(method: str, endpoint: str):
    """Record the start of an HTTP request"""
    ACTIVE_REQUESTS.labels(method=method, endpoint=endpoint).inc()


def record_request_end(method: str, endpoint: str, status_code: int, duration: float):
    """Record the end of an HTTP request"""
    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
    REQUEST_LATENCY.labels(method=method, endpoint=endpoint).observe(duration)
    ACTIVE_REQUESTS.labels(method=method, endpoint=endpoint).dec()


def record_db_query(operation: str, table: str, duration: float):
    """Record a database query"""
    DB_QUERY_LATENCY.labels(operation=operation, table=table).observe(duration)


def record_trade(sector: str, transaction_type: str, volume: float = 1.0):
    """Record an insider trade"""
    TRADE_VOLUME.labels(sector=sector, transaction_type=transaction_type).inc(volume)


def record_filing(form_type: str):
    """Record a SEC filing"""
    FILING_COUNT.labels(form_type=form_type).inc()


def record_notification(notification_type: str, status: str):
    """Record a notification"""
    NOTIFICATION_COUNT.labels(type=notification_type, status=status).inc()


def set_active_users(count: int):
    """Set the number of active users"""
    ACTIVE_USERS.set(count)


def set_cache_hit_ratio(cache_type: str, ratio: float):
    """Set the cache hit ratio"""
    CACHE_HIT_RATIO.labels(cache_type=cache_type).set(ratio)
