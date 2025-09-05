"""
Schemas for audit logs
"""
from datetime import datetime
from typing import Dict, Any, Optional, List

from pydantic import BaseModel, Field

from app.core.logging import AuditEventType


class AuditLogBase(BaseModel):
    """
    Base schema for audit logs
    """
    event_type: AuditEventType
    user_id: Optional[int] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    success: bool = True


class AuditLogCreate(AuditLogBase):
    """
    Schema for creating audit logs
    """
    pass


class AuditLog(AuditLogBase):
    """
    Schema for audit logs
    """
    id: str
    timestamp: datetime
    
    class Config:
        orm_mode = True


class AuditLogSearch(BaseModel):
    """
    Schema for searching audit logs
    """
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    event_types: Optional[List[AuditEventType]] = None
    user_id: Optional[int] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    success: Optional[bool] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class AuditLogSearchResults(BaseModel):
    """
    Schema for audit log search results
    """
    total: int
    results: List[AuditLog]
    limit: int
    offset: int
