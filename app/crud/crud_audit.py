"""
CRUD operations for audit logs
"""
from datetime import datetime
from typing import List, Optional, Dict, Any

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog
from app.core.logging import AuditEventType


class CRUDAuditLog:
    """
    CRUD operations for audit logs
    """
    
    async def create(
        self,
        db: AsyncSession,
        *,
        event_type: AuditEventType,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        success: bool = True,
    ) -> AuditLog:
        """
        Create a new audit log entry
        
        Args:
            db: Database session
            event_type: Type of event
            user_id: ID of user who performed the action
            resource_type: Type of resource affected
            resource_id: ID of resource affected
            details: Additional details about the event
            ip_address: IP address of user
            success: Whether the action was successful
            
        Returns:
            Created audit log entry
        """
        db_obj = AuditLog(
            event_type=event_type,
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            ip_address=ip_address,
            success=success,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        
        return db_obj
        
    async def get(self, db: AsyncSession, id: str) -> Optional[AuditLog]:
        """
        Get audit log entry by ID
        
        Args:
            db: Database session
            id: Audit log entry ID
            
        Returns:
            Audit log entry if found, None otherwise
        """
        result = await db.execute(select(AuditLog).filter(AuditLog.id == id))
        return result.scalars().first()
        
    async def search(
        self,
        db: AsyncSession,
        *,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        event_types: Optional[List[AuditEventType]] = None,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        success: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[AuditLog]:
        """
        Search audit logs
        
        Args:
            db: Database session
            start_time: Start time for search
            end_time: End time for search
            event_types: List of event types to search for
            user_id: User ID to search for
            resource_type: Resource type to search for
            resource_id: Resource ID to search for
            success: Whether the action was successful
            limit: Maximum number of results to return
            offset: Offset for pagination
            
        Returns:
            List of audit log entries
        """
        # Build query
        query = select(AuditLog)
        
        # Apply filters
        filters = []
        
        if start_time:
            filters.append(AuditLog.timestamp >= start_time)
            
        if end_time:
            filters.append(AuditLog.timestamp <= end_time)
            
        if event_types:
            filters.append(AuditLog.event_type.in_(event_types))
            
        if user_id:
            filters.append(AuditLog.user_id == user_id)
            
        if resource_type:
            filters.append(AuditLog.resource_type == resource_type)
            
        if resource_id:
            filters.append(AuditLog.resource_id == resource_id)
            
        if success is not None:
            filters.append(AuditLog.success == success)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Apply pagination
        query = query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
        
    async def count(
        self,
        db: AsyncSession,
        *,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        event_types: Optional[List[AuditEventType]] = None,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        success: Optional[bool] = None,
    ) -> int:
        """
        Count audit logs matching search criteria
        
        Args:
            db: Database session
            start_time: Start time for search
            end_time: End time for search
            event_types: List of event types to search for
            user_id: User ID to search for
            resource_type: Resource type to search for
            resource_id: Resource ID to search for
            success: Whether the action was successful
            
        Returns:
            Number of matching audit log entries
        """
        # Build query
        from sqlalchemy import func
        query = select(func.count()).select_from(AuditLog)
        
        # Apply filters
        filters = []
        
        if start_time:
            filters.append(AuditLog.timestamp >= start_time)
            
        if end_time:
            filters.append(AuditLog.timestamp <= end_time)
            
        if event_types:
            filters.append(AuditLog.event_type.in_(event_types))
            
        if user_id:
            filters.append(AuditLog.user_id == user_id)
            
        if resource_type:
            filters.append(AuditLog.resource_type == resource_type)
            
        if resource_id:
            filters.append(AuditLog.resource_id == resource_id)
            
        if success is not None:
            filters.append(AuditLog.success == success)
            
        if filters:
            query = query.filter(and_(*filters))
            
        # Execute query
        result = await db.execute(query)
        return result.scalar()


# Create a singleton instance
audit_log = CRUDAuditLog()
