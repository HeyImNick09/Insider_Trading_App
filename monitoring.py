"""
Monitoring and health check module for the Insider Trading Application.
Provides health check endpoints, metrics collection, and system monitoring.
"""
import os
import time
import json
import psutil
import sqlite3
import platform
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

# Initialize router
router = APIRouter(tags=["monitoring"])

# Metrics storage
class MetricsCollector:
    """Collector for application metrics"""
    
    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.request_latencies = []
        self.endpoint_stats = {}
        self.start_time = time.time()
        self.db_query_count = 0
        self.db_query_time = 0
        self.last_reset = time.time()
        self.reset_interval = 3600  # Reset detailed metrics every hour
    
    def increment_request(self, endpoint: str, method: str):
        """Increment request counter"""
        self.request_count += 1
        
        # Track per-endpoint stats
        key = f"{method}:{endpoint}"
        if key not in self.endpoint_stats:
            self.endpoint_stats[key] = {"count": 0, "errors": 0, "total_time": 0}
        
        self.endpoint_stats[key]["count"] += 1
    
    def increment_error(self, endpoint: str, method: str):
        """Increment error counter"""
        self.error_count += 1
        
        # Track per-endpoint stats
        key = f"{method}:{endpoint}"
        if key not in self.endpoint_stats:
            self.endpoint_stats[key] = {"count": 0, "errors": 0, "total_time": 0}
        
        self.endpoint_stats[key]["errors"] += 1
    
    def add_latency(self, endpoint: str, method: str, latency: float):
        """Add request latency"""
        self.request_latencies.append(latency)
        
        # Only keep the last 1000 latencies to avoid memory issues
        if len(self.request_latencies) > 1000:
            self.request_latencies.pop(0)
        
        # Track per-endpoint stats
        key = f"{method}:{endpoint}"
        if key in self.endpoint_stats:
            self.endpoint_stats[key]["total_time"] += latency
    
    def increment_db_query(self, query_time: float):
        """Increment database query counter"""
        self.db_query_count += 1
        self.db_query_time += query_time
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get all metrics"""
        # Check if we need to reset detailed metrics
        current_time = time.time()
        if current_time - self.last_reset > self.reset_interval:
            self.request_latencies = []
            self.endpoint_stats = {}
            self.last_reset = current_time
        
        # Calculate metrics
        uptime = current_time - self.start_time
        avg_latency = sum(self.request_latencies) / len(self.request_latencies) if self.request_latencies else 0
        
        # Get top 5 endpoints by request count
        top_endpoints = sorted(
            [{"endpoint": k, **v} for k, v in self.endpoint_stats.items()],
            key=lambda x: x["count"],
            reverse=True
        )[:5]
        
        return {
            "uptime_seconds": uptime,
            "request_count": self.request_count,
            "error_count": self.error_count,
            "error_rate": (self.error_count / self.request_count) if self.request_count > 0 else 0,
            "average_latency_ms": avg_latency * 1000,
            "db_query_count": self.db_query_count,
            "db_query_time_seconds": self.db_query_time,
            "top_endpoints": top_endpoints,
            "timestamp": datetime.utcnow().isoformat()
        }

# Create metrics collector instance
metrics = MetricsCollector()

# Middleware for metrics collection
class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware for collecting request metrics"""
    
    async def dispatch(self, request: Request, call_next):
        # Skip metrics collection for monitoring endpoints
        if request.url.path in ["/health", "/metrics", "/system-info"]:
            return await call_next(request)
        
        # Record start time
        start_time = time.time()
        
        # Process request
        try:
            response = await call_next(request)
            
            # Record metrics
            process_time = time.time() - start_time
            metrics.increment_request(request.url.path, request.method)
            metrics.add_latency(request.url.path, request.method, process_time)
            
            # Check for error responses
            if response.status_code >= 400:
                metrics.increment_error(request.url.path, request.method)
            
            return response
        except Exception:
            # Record error
            metrics.increment_error(request.url.path, request.method)
            raise
    
# Database connection wrapper for metrics
class MetricsDBConnection:
    """Wrapper for database connection with metrics collection"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute query with metrics collection"""
        start_time = time.time()
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute(query, params)
            result = [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
            
        # Record metrics
        query_time = time.time() - start_time
        metrics.increment_db_query(query_time)
        
        return result

# Health check functions
def check_database_connection(db_path: str) -> Dict[str, Any]:
    """Check database connection"""
    start_time = time.time()
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()[0] == 1
        conn.close()
        
        return {
            "name": "database",
            "status": "healthy" if result else "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "connection": "successful" if result else "failed"
            }
        }
    except Exception as e:
        return {
            "name": "database",
            "status": "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "error": str(e)
            }
        }

def check_disk_space() -> Dict[str, Any]:
    """Check disk space"""
    start_time = time.time()
    try:
        disk = psutil.disk_usage('/')
        
        # Consider unhealthy if less than 10% free space
        is_healthy = disk.percent < 90
        
        return {
            "name": "disk",
            "status": "healthy" if is_healthy else "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "free_gb": round(disk.free / (1024**3), 2),
                "percent_used": disk.percent
            }
        }
    except Exception as e:
        return {
            "name": "disk",
            "status": "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "error": str(e)
            }
        }

def check_memory() -> Dict[str, Any]:
    """Check memory usage"""
    start_time = time.time()
    try:
        memory = psutil.virtual_memory()
        
        # Consider unhealthy if less than 10% free memory
        is_healthy = memory.percent < 90
        
        return {
            "name": "memory",
            "status": "healthy" if is_healthy else "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "total_gb": round(memory.total / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "free_gb": round(memory.free / (1024**3), 2),
                "percent_used": memory.percent
            }
        }
    except Exception as e:
        return {
            "name": "memory",
            "status": "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "error": str(e)
            }
        }

def check_cpu() -> Dict[str, Any]:
    """Check CPU usage"""
    start_time = time.time()
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # Consider unhealthy if CPU usage is above 90%
        is_healthy = cpu_percent < 90
        
        return {
            "name": "cpu",
            "status": "healthy" if is_healthy else "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "percent_used": cpu_percent,
                "cores": psutil.cpu_count()
            }
        }
    except Exception as e:
        return {
            "name": "cpu",
            "status": "unhealthy",
            "latency_ms": (time.time() - start_time) * 1000,
            "details": {
                "error": str(e)
            }
        }

# Routes
@router.get("/health")
def health_check(response: Response):
    """Health check endpoint"""
    db_path = os.environ.get("SQLITE_DB_PATH", "./insider_trading.db")
    
    # Run health checks
    checks = [
        check_database_connection(db_path),
        check_disk_space(),
        check_memory(),
        check_cpu()
    ]
    
    # Determine overall status
    is_healthy = all(check["status"] == "healthy" for check in checks)
    
    # Set response status code
    if not is_healthy:
        response.status_code = 503
    
    return {
        "status": "healthy" if is_healthy else "unhealthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": os.environ.get("APP_VERSION", "1.0.0"),
        "checks": checks
    }

@router.get("/metrics")
def get_metrics():
    """Metrics endpoint"""
    return metrics.get_metrics()

@router.get("/system-info")
def system_info():
    """System information endpoint"""
    return {
        "system": {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "platform_release": platform.release(),
            "processor": platform.processor(),
            "architecture": platform.architecture()[0],
            "python_version": platform.python_version(),
            "hostname": platform.node()
        },
        "resources": {
            "cpu_count": psutil.cpu_count(),
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_total": psutil.virtual_memory().total,
            "memory_available": psutil.virtual_memory().available,
            "memory_percent": psutil.virtual_memory().percent,
            "disk_total": psutil.disk_usage('/').total,
            "disk_free": psutil.disk_usage('/').free,
            "disk_percent": psutil.disk_usage('/').percent
        },
        "process": {
            "pid": os.getpid(),
            "memory_usage": psutil.Process(os.getpid()).memory_info().rss,
            "cpu_usage": psutil.Process(os.getpid()).cpu_percent(interval=0.1),
            "threads": len(psutil.Process(os.getpid()).threads()),
            "start_time": datetime.fromtimestamp(psutil.Process(os.getpid()).create_time()).isoformat()
        },
        "timestamp": datetime.utcnow().isoformat()
    }

# Setup function
def setup_monitoring(app):
    """Set up monitoring for the application"""
    # Add middleware
    app.add_middleware(MetricsMiddleware)
    
    # Include router
    app.include_router(router, prefix="/monitoring")
    
    # Add direct health check route
    @app.get("/health")
    def root_health_check(response: Response):
        """Root health check endpoint"""
        db_path = os.environ.get("SQLITE_DB_PATH", "./insider_trading.db")
        
        # Run database check only for quick health check
        db_check = check_database_connection(db_path)
        
        # Set response status code
        if db_check["status"] != "healthy":
            response.status_code = 503
        
        return {
            "status": db_check["status"],
            "timestamp": datetime.utcnow().isoformat(),
            "version": os.environ.get("APP_VERSION", "1.0.0")
        }
