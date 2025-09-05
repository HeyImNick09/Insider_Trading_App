"""
API endpoints for system monitoring dashboard
"""
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.middleware.auth import has_permission
from app.models.user import User, Permission
from app.core.monitoring import monitoring_service
from app.schemas.monitoring import (
    SystemMetric, APIMetric, ResourceUsage, DatabaseMetric,
    MetricTimeRange, MetricSummary
)

router = APIRouter()


@router.get("/system-metrics", response_model=List[SystemMetric])
async def get_system_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_MONITORING)),
    metric_type: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Get system metrics with filtering and pagination.
    
    Requires VIEW_MONITORING permission.
    """
    return await monitoring_service.get_system_metrics(
        db,
        metric_type=metric_type,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
        offset=offset,
    )


@router.get("/resource-usage", response_model=List[ResourceUsage])
async def get_resource_usage(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_MONITORING)),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Get resource usage metrics with filtering and pagination.
    
    Requires VIEW_MONITORING permission.
    """
    return await monitoring_service.get_resource_usage(
        db,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
        offset=offset,
    )


@router.get("/api-metrics", response_model=List[APIMetric])
async def get_api_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_MONITORING)),
    endpoint: Optional[str] = None,
    method: Optional[str] = None,
    status_code: Optional[int] = None,
    user_id: Optional[int] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Get API metrics with filtering and pagination.
    
    Requires VIEW_MONITORING permission.
    """
    return await monitoring_service.get_api_metrics(
        db,
        endpoint=endpoint,
        method=method,
        status_code=status_code,
        user_id=user_id,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
        offset=offset,
    )


@router.get("/database-metrics", response_model=List[DatabaseMetric])
async def get_database_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_MONITORING)),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Get database metrics with filtering and pagination.
    
    Requires VIEW_MONITORING permission.
    """
    return await monitoring_service.get_database_metrics(
        db,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
        offset=offset,
    )


@router.get("/metric-summary/{metric_type}", response_model=MetricSummary)
async def get_metric_summary(
    metric_type: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_MONITORING)),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
):
    """
    Get summary statistics for a specific metric type.
    
    Requires VIEW_MONITORING permission.
    """
    count, min_value, max_value, avg_value, last_value, last_timestamp = await monitoring_service.get_metric_summary(
        db,
        metric_type=metric_type,
        start_time=start_time,
        end_time=end_time,
    )
    
    return {
        "metric_type": metric_type,
        "count": count,
        "min_value": min_value or 0,
        "max_value": max_value or 0,
        "avg_value": avg_value or 0,
        "last_value": last_value or 0,
        "last_timestamp": last_timestamp,
    }


@router.get("/dashboard-summary")
async def get_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_MONITORING)),
):
    """
    Get a summary of system metrics for the dashboard.
    
    Requires VIEW_MONITORING permission.
    """
    # Get time range for last 24 hours
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=24)
    
    # Get latest resource usage
    resource_usage = await monitoring_service.get_resource_usage(
        db,
        limit=1,
    )
    
    # Get API metrics summary
    api_metrics_count = 0
    api_metrics_avg_response_time = 0
    api_metrics_error_count = 0
    
    api_metrics = await monitoring_service.get_api_metrics(
        db,
        start_time=start_time,
        end_time=end_time,
        limit=1000,
    )
    
    if api_metrics:
        api_metrics_count = len(api_metrics)
        api_metrics_avg_response_time = sum(m.response_time for m in api_metrics) / api_metrics_count if api_metrics_count > 0 else 0
        api_metrics_error_count = sum(1 for m in api_metrics if m.status_code >= 400)
    
    # Get database metrics
    db_metrics = await monitoring_service.get_database_metrics(
        db,
        limit=1,
    )
    
    # Build summary
    summary = {
        "system": {
            "cpu_usage": resource_usage[0].cpu_usage if resource_usage else 0,
            "memory_usage": resource_usage[0].memory_usage if resource_usage else 0,
            "disk_usage": resource_usage[0].disk_usage if resource_usage else 0,
        },
        "api": {
            "request_count_24h": api_metrics_count,
            "avg_response_time_ms": api_metrics_avg_response_time,
            "error_count_24h": api_metrics_error_count,
            "success_rate": (api_metrics_count - api_metrics_error_count) / api_metrics_count * 100 if api_metrics_count > 0 else 100,
        },
        "database": {
            "query_count": db_metrics[0].query_count if db_metrics else 0,
            "slow_query_count": db_metrics[0].slow_query_count if db_metrics else 0,
            "avg_query_time_ms": db_metrics[0].avg_query_time if db_metrics else 0,
            "connection_count": db_metrics[0].connection_count if db_metrics else 0,
        },
        "timestamp": datetime.utcnow(),
    }
    
    return summary
