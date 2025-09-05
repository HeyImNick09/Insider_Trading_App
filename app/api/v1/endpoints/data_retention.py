"""
Data retention API endpoints for managing data storage and cleanup
"""
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_200_OK

from app.api.deps import get_db
from app.middleware.auth import has_permission
from app.models.user import User, Permission
from app.core.data_retention import (
    data_retention_policy,
    get_data_retention_stats,
    RETENTION_PERIODS,
)

router = APIRouter()


@router.get("/stats", response_model=Dict[str, Any])
async def get_retention_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Get data retention statistics.
    
    Requires MANAGE_SYSTEM permission.
    """
    stats = await get_data_retention_stats(db)
    return stats


@router.get("/periods", response_model=Dict[str, int])
async def get_retention_periods(
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Get data retention periods.
    
    Requires MANAGE_SYSTEM permission.
    """
    return RETENTION_PERIODS


@router.post("/cleanup", response_model=Dict[str, int])
async def run_data_cleanup(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Run data retention cleanup manually.
    
    Requires MANAGE_SYSTEM permission.
    """
    # Run cleanup in background task to avoid blocking the request
    background_tasks.add_task(data_retention_policy.run_cleanup, db)
    
    return {
        "status": HTTP_200_OK,
        "message": "Data retention cleanup started in background",
    }


@router.post("/cleanup/{data_type}", response_model=Dict[str, int])
async def run_specific_data_cleanup(
    data_type: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(has_permission(Permission.MANAGE_SYSTEM)),
):
    """
    Run data retention cleanup for a specific data type.
    
    Requires MANAGE_SYSTEM permission.
    """
    # Check if data type exists
    if data_type not in RETENTION_PERIODS:
        raise HTTPException(
            status_code=404,
            detail=f"Data type {data_type} not found",
        )
        
    # Get cleanup method for data type
    cleanup_method = getattr(data_retention_policy, f"cleanup_{data_type}", None)
    
    if not cleanup_method:
        raise HTTPException(
            status_code=404,
            detail=f"Cleanup method for data type {data_type} not found",
        )
        
    # Run cleanup
    deleted_count = await cleanup_method(db)
    
    return {
        "data_type": data_type,
        "deleted_count": deleted_count,
    }
