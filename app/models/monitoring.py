"""
Models for system monitoring and performance metrics
"""
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

from sqlalchemy import Column, String, Float, DateTime, JSON, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class SystemMetric(Base):
    """
    Model for storing system performance metrics
    """
    __tablename__ = "system_metrics"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    metric_type = Column(String, nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    host = Column(String, nullable=False, index=True)
    service = Column(String, nullable=False, index=True)
    tags = Column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<SystemMetric(id={self.id}, metric_type={self.metric_type}, value={self.value})>"


class APIMetric(Base):
    """
    Model for storing API performance metrics
    """
    __tablename__ = "api_metrics"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    endpoint = Column(String, nullable=False, index=True)
    method = Column(String, nullable=False, index=True)
    status_code = Column(Integer, nullable=False, index=True)
    response_time = Column(Float, nullable=False)  # in milliseconds
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    ip_address = Column(String, nullable=True)
    request_size = Column(Integer, nullable=True)  # in bytes
    response_size = Column(Integer, nullable=True)  # in bytes
    
    # Relationships
    user = relationship("User", back_populates="api_metrics")
    
    def __repr__(self):
        return f"<APIMetric(id={self.id}, endpoint={self.endpoint}, status_code={self.status_code})>"


class ResourceUsage(Base):
    """
    Model for storing resource usage metrics (CPU, memory, disk, etc.)
    """
    __tablename__ = "resource_usage"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    host = Column(String, nullable=False, index=True)
    cpu_usage = Column(Float, nullable=False)  # percentage
    memory_usage = Column(Float, nullable=False)  # percentage
    memory_used = Column(Float, nullable=False)  # in MB
    memory_total = Column(Float, nullable=False)  # in MB
    disk_usage = Column(Float, nullable=False)  # percentage
    disk_used = Column(Float, nullable=False)  # in GB
    disk_total = Column(Float, nullable=False)  # in GB
    network_in = Column(Float, nullable=True)  # in KB/s
    network_out = Column(Float, nullable=True)  # in KB/s
    
    def __repr__(self):
        return f"<ResourceUsage(id={self.id}, host={self.host}, cpu_usage={self.cpu_usage})>"


class DatabaseMetric(Base):
    """
    Model for storing database performance metrics
    """
    __tablename__ = "database_metrics"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    host = Column(String, nullable=False, index=True)
    database = Column(String, nullable=False, index=True)
    query_count = Column(Integer, nullable=False)
    slow_query_count = Column(Integer, nullable=False)
    avg_query_time = Column(Float, nullable=False)  # in milliseconds
    max_query_time = Column(Float, nullable=False)  # in milliseconds
    connection_count = Column(Integer, nullable=False)
    details = Column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<DatabaseMetric(id={self.id}, database={self.database}, avg_query_time={self.avg_query_time})>"
