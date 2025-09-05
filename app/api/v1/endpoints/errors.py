"""
API endpoints for error reporting and tracking
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND, HTTP_403_FORBIDDEN

from app.api.deps import get_db
from app.middleware.auth import has_permission, get_current_user
from app.models.user import User, Permission
from app.crud.crud_error import error_report, error_comment
from app.schemas.error import (
    ErrorReport, ErrorReportCreate, ErrorReportUpdate,
    ErrorComment, ErrorCommentCreate, ErrorReportFilter,
    ErrorReportSummary
)

router = APIRouter()


@router.post("/", response_model=ErrorReport)
async def create_error_report(
    error_in: ErrorReportCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    """
    Create a new error report.
    
    This endpoint can be used by both authenticated and unauthenticated users.
    If authenticated, the user ID will be associated with the error report.
    """
    # Associate user ID if authenticated
    if current_user:
        error_in.user_id = current_user.id
        
    return await error_report.create(db, obj_in=error_in)


@router.get("/", response_model=List[ErrorReport])
async def search_error_reports(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_ERRORS)),
    error_type: Optional[str] = None,
    component: Optional[str] = None,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    environment: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    user_id: Optional[int] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Search error reports with filtering and pagination.
    
    Requires VIEW_ERRORS permission.
    """
    # Count total matching error reports
    total = await error_report.count(
        db,
        error_type=error_type,
        component=component,
        severity=severity,
        status=status,
        environment=environment,
        start_time=start_time,
        end_time=end_time,
        user_id=user_id,
    )
    
    # Get error reports
    reports = await error_report.search(
        db,
        error_type=error_type,
        component=component,
        severity=severity,
        status=status,
        environment=environment,
        start_time=start_time,
        end_time=end_time,
        user_id=user_id,
        limit=limit,
        offset=offset,
    )
    
    return reports


@router.get("/summary", response_model=ErrorReportSummary)
async def get_error_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_ERRORS)),
    days: int = Query(7, ge=1, le=90),
):
    """
    Get a summary of error reports.
    
    Requires VIEW_ERRORS permission.
    """
    return await error_report.get_summary(db, days=days)


@router.get("/{error_id}", response_model=ErrorReport)
async def get_error_report(
    error_id: str = Path(..., title="The ID of the error report to get"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_ERRORS)),
):
    """
    Get a specific error report by ID.
    
    Requires VIEW_ERRORS permission.
    """
    db_obj = await error_report.get(db, id=error_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Error report not found",
        )
    return db_obj


@router.put("/{error_id}", response_model=ErrorReport)
async def update_error_report(
    error_in: ErrorReportUpdate,
    error_id: str = Path(..., title="The ID of the error report to update"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_ERRORS)),
):
    """
    Update an error report.
    
    Requires MANAGE_ERRORS permission.
    """
    db_obj = await error_report.get(db, id=error_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Error report not found",
        )
        
    # If marking as resolved, set the resolver
    if error_in.status == "resolved":
        db_obj.resolved_by = current_user.id
        
    return await error_report.update(db, db_obj=db_obj, obj_in=error_in)


@router.post("/{error_id}/comments", response_model=ErrorComment)
async def add_error_comment(
    comment_in: ErrorCommentCreate,
    error_id: str = Path(..., title="The ID of the error report to comment on"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_ERRORS)),
):
    """
    Add a comment to an error report.
    
    Requires VIEW_ERRORS permission.
    """
    # Check if error report exists
    db_obj = await error_report.get(db, id=error_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Error report not found",
        )
        
    return await error_comment.create(
        db,
        error_report_id=error_id,
        user_id=current_user.id,
        comment=comment_in.comment,
    )


@router.get("/{error_id}/comments", response_model=List[ErrorComment])
async def get_error_comments(
    error_id: str = Path(..., title="The ID of the error report to get comments for"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.VIEW_ERRORS)),
):
    """
    Get comments for an error report.
    
    Requires VIEW_ERRORS permission.
    """
    # Check if error report exists
    db_obj = await error_report.get(db, id=error_id)
    if not db_obj:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Error report not found",
        )
        
    return await error_comment.get_by_error_report(db, error_report_id=error_id)
