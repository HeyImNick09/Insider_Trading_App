"""
System monitoring service for collecting and storing system metrics
"""
import os
import time
import logging
import platform
import psutil
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.monitoring import SystemMetric, APIMetric, ResourceUsage, DatabaseMetric
from app.schemas.monitoring import (
    SystemMetricCreate, APIMetricCreate, ResourceUsageCreate, DatabaseMetricCreate
)
from app.core.config import settings

logger = logging.getLogger(__name__)


class MonitoringService:
    """
    Service for collecting and storing system metrics
    """
    def __init__(self):
        self.hostname = platform.node()
        self.service_name = settings.PROJECT_NAME
        self.collection_interval = settings.MONITORING_COLLECTION_INTERVAL
        self.retention_days = settings.MONITORING_RETENTION_DAYS
        self.is_running = False
        self.collection_task = None
        self.cleanup_task = None
    
    async def start(self):
        """
        Start the monitoring service
        """
        if self.is_running:
            logger.warning("Monitoring service is already running")
            return
            
        logger.info("Starting monitoring service")
        self.is_running = True
        
        # Start collection task
        self.collection_task = asyncio.create_task(self._collect_metrics_loop())
        
        # Start cleanup task
        self.cleanup_task = asyncio.create_task(self._cleanup_metrics_loop())
        
        logger.info("Monitoring service started")
    
    async def stop(self):
        """
        Stop the monitoring service
        """
        if not self.is_running:
            logger.warning("Monitoring service is not running")
            return
            
        logger.info("Stopping monitoring service")
        self.is_running = False
        
        # Cancel tasks
        if self.collection_task:
            self.collection_task.cancel()
            
        if self.cleanup_task:
            self.cleanup_task.cancel()
            
        logger.info("Monitoring service stopped")
    
    async def _collect_metrics_loop(self):
        """
        Collect metrics in a loop
        """
        while self.is_running:
            try:
                await self._collect_metrics()
            except Exception as e:
                logger.error(f"Error collecting metrics: {e}")
                
            await asyncio.sleep(self.collection_interval)
    
    async def _cleanup_metrics_loop(self):
        """
        Clean up old metrics in a loop
        """
        # Run cleanup once per day
        cleanup_interval = 24 * 60 * 60
        
        while self.is_running:
            try:
                await self._cleanup_metrics()
            except Exception as e:
                logger.error(f"Error cleaning up metrics: {e}")
                
            await asyncio.sleep(cleanup_interval)
    
    async def _collect_metrics(self):
        """
        Collect system metrics
        """
        logger.debug("Collecting system metrics")
        
        # Get database session
        async for db in get_db():
            # Collect resource usage
            await self._collect_resource_usage(db)
            
            # Collect database metrics
            await self._collect_database_metrics(db)
            
            # Collect custom system metrics
            await self._collect_system_metrics(db)
    
    async def _collect_resource_usage(self, db: AsyncSession):
        """
        Collect resource usage metrics
        """
        # Get CPU usage
        cpu_usage = psutil.cpu_percent(interval=1)
        
        # Get memory usage
        memory = psutil.virtual_memory()
        memory_usage = memory.percent
        memory_used = memory.used / (1024 * 1024)  # Convert to MB
        memory_total = memory.total / (1024 * 1024)  # Convert to MB
        
        # Get disk usage
        disk = psutil.disk_usage('/')
        disk_usage = disk.percent
        disk_used = disk.used / (1024 * 1024 * 1024)  # Convert to GB
        disk_total = disk.total / (1024 * 1024 * 1024)  # Convert to GB
        
        # Get network usage
        net_io_counters = psutil.net_io_counters()
        network_in = net_io_counters.bytes_recv / 1024  # Convert to KB
        network_out = net_io_counters.bytes_sent / 1024  # Convert to KB
        
        # Create resource usage object
        resource_usage = ResourceUsage(
            host=self.hostname,
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            memory_used=memory_used,
            memory_total=memory_total,
            disk_usage=disk_usage,
            disk_used=disk_used,
            disk_total=disk_total,
            network_in=network_in,
            network_out=network_out,
        )
        
        # Save to database
        db.add(resource_usage)
        await db.commit()
    
    async def _collect_database_metrics(self, db: AsyncSession):
        """
        Collect database metrics
        """
        # This is a placeholder for actual database metrics collection
        # In a real implementation, you would query the database for metrics
        
        # Create database metric object
        database_metric = DatabaseMetric(
            host=self.hostname,
            database=settings.POSTGRES_DB,
            query_count=100,
            slow_query_count=5,
            avg_query_time=10.5,
            max_query_time=50.2,
            connection_count=10,
            details={
                "active_connections": 5,
                "idle_connections": 5,
                "tables": 20,
                "size_mb": 100,
            },
        )
        
        # Save to database
        db.add(database_metric)
        await db.commit()
    
    async def _collect_system_metrics(self, db: AsyncSession):
        """
        Collect custom system metrics
        """
        # Collect various system metrics
        metrics = [
            {
                "metric_type": "system.uptime",
                "value": time.time() - psutil.boot_time(),
                "unit": "seconds",
                "tags": {"boot_time": psutil.boot_time()},
            },
            {
                "metric_type": "system.cpu.load_avg_1m",
                "value": os.getloadavg()[0] if hasattr(os, 'getloadavg') else 0,
                "unit": "load",
                "tags": {},
            },
            {
                "metric_type": "system.memory.available",
                "value": psutil.virtual_memory().available / (1024 * 1024),
                "unit": "MB",
                "tags": {},
            },
            {
                "metric_type": "system.disk.free",
                "value": psutil.disk_usage('/').free / (1024 * 1024 * 1024),
                "unit": "GB",
                "tags": {"path": "/"},
            },
        ]
        
        # Save metrics to database
        for metric_data in metrics:
            metric = SystemMetric(
                metric_type=metric_data["metric_type"],
                value=metric_data["value"],
                unit=metric_data["unit"],
                host=self.hostname,
                service=self.service_name,
                tags=metric_data["tags"],
            )
            
            db.add(metric)
        
        await db.commit()
    
    async def _cleanup_metrics(self):
        """
        Clean up old metrics
        """
        logger.info("Cleaning up old metrics")
        
        # Calculate cutoff date
        cutoff_date = datetime.utcnow() - timedelta(days=self.retention_days)
        
        # Get database session
        async for db in get_db():
            # Delete old system metrics
            await db.execute(
                SystemMetric.__table__.delete().where(SystemMetric.timestamp < cutoff_date)
            )
            
            # Delete old API metrics
            await db.execute(
                APIMetric.__table__.delete().where(APIMetric.timestamp < cutoff_date)
            )
            
            # Delete old resource usage metrics
            await db.execute(
                ResourceUsage.__table__.delete().where(ResourceUsage.timestamp < cutoff_date)
            )
            
            # Delete old database metrics
            await db.execute(
                DatabaseMetric.__table__.delete().where(DatabaseMetric.timestamp < cutoff_date)
            )
            
            await db.commit()
            
        logger.info(f"Cleaned up metrics older than {cutoff_date}")
    
    async def record_api_metric(
        self,
        db: AsyncSession,
        endpoint: str,
        method: str,
        status_code: int,
        response_time: float,
        user_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        request_size: Optional[int] = None,
        response_size: Optional[int] = None,
    ):
        """
        Record API metric
        
        Args:
            db: Database session
            endpoint: API endpoint
            method: HTTP method
            status_code: HTTP status code
            response_time: Response time in milliseconds
            user_id: User ID
            ip_address: IP address
            request_size: Request size in bytes
            response_size: Response size in bytes
        """
        # Create API metric object
        api_metric = APIMetric(
            endpoint=endpoint,
            method=method,
            status_code=status_code,
            response_time=response_time,
            user_id=user_id,
            ip_address=ip_address,
            request_size=request_size,
            response_size=response_size,
        )
        
        # Save to database
        db.add(api_metric)
        await db.commit()
    
    async def get_system_metrics(
        self,
        db: AsyncSession,
        metric_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[SystemMetric]:
        """
        Get system metrics
        
        Args:
            db: Database session
            metric_type: Metric type filter
            start_time: Start time filter
            end_time: End time filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of system metrics
        """
        # Build query
        query = select(SystemMetric)
        
        # Apply filters
        filters = []
        
        if metric_type:
            filters.append(SystemMetric.metric_type == metric_type)
            
        if start_time:
            filters.append(SystemMetric.timestamp >= start_time)
            
        if end_time:
            filters.append(SystemMetric.timestamp <= end_time)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(SystemMetric.timestamp.desc()).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_resource_usage(
        self,
        db: AsyncSession,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[ResourceUsage]:
        """
        Get resource usage metrics
        
        Args:
            db: Database session
            start_time: Start time filter
            end_time: End time filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of resource usage metrics
        """
        # Build query
        query = select(ResourceUsage)
        
        # Apply filters
        filters = []
        
        if start_time:
            filters.append(ResourceUsage.timestamp >= start_time)
            
        if end_time:
            filters.append(ResourceUsage.timestamp <= end_time)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(ResourceUsage.timestamp.desc()).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_api_metrics(
        self,
        db: AsyncSession,
        endpoint: Optional[str] = None,
        method: Optional[str] = None,
        status_code: Optional[int] = None,
        user_id: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[APIMetric]:
        """
        Get API metrics
        
        Args:
            db: Database session
            endpoint: Endpoint filter
            method: HTTP method filter
            status_code: Status code filter
            user_id: User ID filter
            start_time: Start time filter
            end_time: End time filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of API metrics
        """
        # Build query
        query = select(APIMetric)
        
        # Apply filters
        filters = []
        
        if endpoint:
            filters.append(APIMetric.endpoint == endpoint)
            
        if method:
            filters.append(APIMetric.method == method)
            
        if status_code:
            filters.append(APIMetric.status_code == status_code)
            
        if user_id:
            filters.append(APIMetric.user_id == user_id)
            
        if start_time:
            filters.append(APIMetric.timestamp >= start_time)
            
        if end_time:
            filters.append(APIMetric.timestamp <= end_time)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(APIMetric.timestamp.desc()).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_database_metrics(
        self,
        db: AsyncSession,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[DatabaseMetric]:
        """
        Get database metrics
        
        Args:
            db: Database session
            start_time: Start time filter
            end_time: End time filter
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of database metrics
        """
        # Build query
        query = select(DatabaseMetric)
        
        # Apply filters
        filters = []
        
        if start_time:
            filters.append(DatabaseMetric.timestamp >= start_time)
            
        if end_time:
            filters.append(DatabaseMetric.timestamp <= end_time)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(DatabaseMetric.timestamp.desc()).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_metric_summary(
        self,
        db: AsyncSession,
        metric_type: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Tuple[int, float, float, float, float, datetime]:
        """
        Get summary statistics for a metric type
        
        Args:
            db: Database session
            metric_type: Metric type
            start_time: Start time filter
            end_time: End time filter
            
        Returns:
            Tuple of (count, min_value, max_value, avg_value, last_value, last_timestamp)
        """
        # Build query for count, min, max, avg
        query = select(
            func.count(SystemMetric.id),
            func.min(SystemMetric.value),
            func.max(SystemMetric.value),
            func.avg(SystemMetric.value),
        ).filter(SystemMetric.metric_type == metric_type)
        
        # Apply time filters
        if start_time:
            query = query.filter(SystemMetric.timestamp >= start_time)
            
        if end_time:
            query = query.filter(SystemMetric.timestamp <= end_time)
        
        # Execute query
        result = await db.execute(query)
        count, min_value, max_value, avg_value = result.one()
        
        # Get last value and timestamp
        last_query = select(SystemMetric.value, SystemMetric.timestamp).filter(
            SystemMetric.metric_type == metric_type
        ).order_by(SystemMetric.timestamp.desc()).limit(1)
        
        # Apply time filters
        if start_time:
            last_query = last_query.filter(SystemMetric.timestamp >= start_time)
            
        if end_time:
            last_query = last_query.filter(SystemMetric.timestamp <= end_time)
        
        # Execute query
        last_result = await db.execute(last_query)
        last_row = last_result.first()
        
        if last_row:
            last_value, last_timestamp = last_row
        else:
            last_value, last_timestamp = 0, datetime.utcnow()
        
        return count, min_value, max_value, avg_value, last_value, last_timestamp


# Create a singleton instance
monitoring_service = MonitoringService()
