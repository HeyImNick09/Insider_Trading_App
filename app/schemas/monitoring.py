"""
Schemas for system monitoring and performance metrics
"""
from datetime import datetime
from typing import Dict, Any, Optional, List

from pydantic import BaseModel, Field


class SystemMetricBase(BaseModel):
    """
    Base schema for system metrics
    """
    metric_type: str
    value: float
    unit: str
    host: str
    service: str
    tags: Optional[Dict[str, Any]] = None


class SystemMetricCreate(SystemMetricBase):
    """
    Schema for creating system metrics
    """
    pass


class SystemMetric(SystemMetricBase):
    """
    Schema for system metrics
    """
    id: str
    timestamp: datetime
    
    class Config:
        orm_mode = True


class APIMetricBase(BaseModel):
    """
    Base schema for API metrics
    """
    endpoint: str
    method: str
    status_code: int
    response_time: float
    user_id: Optional[int] = None
    ip_address: Optional[str] = None
    request_size: Optional[int] = None
    response_size: Optional[int] = None


class APIMetricCreate(APIMetricBase):
    """
    Schema for creating API metrics
    """
    pass


class APIMetric(APIMetricBase):
    """
    Schema for API metrics
    """
    id: str
    timestamp: datetime
    
    class Config:
        orm_mode = True


class ResourceUsageBase(BaseModel):
    """
    Base schema for resource usage
    """
    host: str
    cpu_usage: float
    memory_usage: float
    memory_used: float
    memory_total: float
    disk_usage: float
    disk_used: float
    disk_total: float
    network_in: Optional[float] = None
    network_out: Optional[float] = None


class ResourceUsageCreate(ResourceUsageBase):
    """
    Schema for creating resource usage
    """
    pass


class ResourceUsage(ResourceUsageBase):
    """
    Schema for resource usage
    """
    id: str
    timestamp: datetime
    
    class Config:
        orm_mode = True


class DatabaseMetricBase(BaseModel):
    """
    Base schema for database metrics
    """
    host: str
    database: str
    query_count: int
    slow_query_count: int
    avg_query_time: float
    max_query_time: float
    connection_count: int
    details: Optional[Dict[str, Any]] = None


class DatabaseMetricCreate(DatabaseMetricBase):
    """
    Schema for creating database metrics
    """
    pass


class DatabaseMetric(DatabaseMetricBase):
    """
    Schema for database metrics
    """
    id: str
    timestamp: datetime
    
    class Config:
        orm_mode = True


class MetricTimeRange(BaseModel):
    """
    Schema for metric time range query
    """
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class MetricSummary(BaseModel):
    """
    Schema for metric summary
    """
    metric_type: str
    count: int
    min_value: float
    max_value: float
    avg_value: float
    last_value: float
    last_timestamp: datetime
