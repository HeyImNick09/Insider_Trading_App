import time
from typing import Callable

from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.v1.endpoints.metrics import record_request_start, record_request_end


class PrometheusMiddleware(BaseHTTPMiddleware):
    """
    Middleware to collect metrics for Prometheus.
    
    This middleware tracks:
    - Request counts by method, endpoint, and status code
    - Request latency by method and endpoint
    - Active requests by method and endpoint
    """
    
    def __init__(self, app: FastAPI):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Extract method and path for metrics
        method = request.method
        path = request.url.path
        
        # Skip metrics endpoint itself to avoid recursion
        if path == "/api/v1/metrics":
            return await call_next(request)
        
        # Record request start
        record_request_start(method=method, endpoint=path)
        
        # Track request timing
        start_time = time.time()
        
        # Process request
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            # Record error metrics and re-raise
            status_code = 500
            record_request_end(
                method=method,
                endpoint=path,
                status_code=status_code,
                duration=time.time() - start_time
            )
            raise e
        
        # Record request end
        record_request_end(
            method=method,
            endpoint=path,
            status_code=status_code,
            duration=time.time() - start_time
        )
        
        return response


def setup_metrics(app: FastAPI) -> None:
    """
    Setup metrics middleware for the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    app.add_middleware(PrometheusMiddleware)
