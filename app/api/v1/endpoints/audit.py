"""
Audit log API endpoints for tracking system activity
"""
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND

from app.api.deps import get_db
from app.middleware.auth import has_permission
from app.models.user import User, Permission
from app.crud.crud_audit import audit_log as crud_audit
from app.schemas.audit import AuditLog, AuditLogSearch, AuditLogSearchResults
from app.core.logging import AuditEventType

router = APIRouter()


@router.get("/", response_model=AuditLogSearchResults)
async def search_audit_logs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_AUDIT_LOGS)),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    event_types: List[AuditEventType] = Query(None),
    user_id: Optional[int] = None,
    resource_type: Optional[str] = None,
    resource_id: Optional[str] = None,
    success: Optional[bool] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Search audit logs with filtering and pagination.
    
    Requires VIEW_AUDIT_LOGS permission.
    """
    # Count total matching audit logs
    total = await crud_audit.count(
        db,
        start_time=start_time,
        end_time=end_time,
        event_types=event_types,
        user_id=user_id,
        resource_type=resource_type,
        resource_id=resource_id,
        success=success,
    )
    
    # Get audit logs
    audit_logs = await crud_audit.search(
        db,
        start_time=start_time,
        end_time=end_time,
        event_types=event_types,
        user_id=user_id,
        resource_type=resource_type,
        resource_id=resource_id,
        success=success,
        limit=limit,
        offset=offset,
    )
    
    return {
        "total": total,
        "results": audit_logs,
        "limit": limit,
        "offset": offset,
    }


@router.get("/events", response_model=List[str])
async def get_event_types(
    current_user: User = Depends(has_permission(Permission.VIEW_AUDIT_LOGS)),
):
    """
    Get all available audit event types.
    
    Requires VIEW_AUDIT_LOGS permission.
    """
    return [event_type.value for event_type in AuditEventType]


@router.get("/{audit_log_id}", response_model=AuditLog)
async def get_audit_log(
    audit_log_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_AUDIT_LOGS)),
):
    """
    Get a specific audit log by ID.
    
    Requires VIEW_AUDIT_LOGS permission.
    """
    audit_log = await crud_audit.get(db, id=audit_log_id)
    if not audit_log:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Audit log not found",
        )
    return audit_log
