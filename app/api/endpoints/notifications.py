"""
Notification endpoints
"""
from typing import Any, List, Optional, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.schemas.trading import Notification, NotificationCreate, AlertSetting, AlertSettingCreate, AlertSettingUpdate
from app.schemas.user import User
from app.services.notifications import (
    create_notification, get_notification_by_id, get_notifications,
    mark_notification_as_read, delete_notification,
    get_alert_settings, create_alert_settings, update_alert_settings,
    process_trade_notifications, process_batch_notifications
)

router = APIRouter()


@router.get("/", response_model=List[Notification])
async def read_notifications(
    skip: int = 0,
    limit: int = 100,
    unread_only: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Retrieve notifications for the current user.
    """
    notifications = await get_notifications(
        db, 
        user_id=current_user.id,
        skip=skip, 
        limit=limit,
        unread_only=unread_only
    )
    return notifications


@router.post("/", response_model=Notification)
async def create_new_notification(
    notification_in: NotificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Create new notification.
    """
    # Ensure the notification is for the current user
    if notification_in.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to create notification for another user",
        )
    notification = await create_notification(db, notification_in=notification_in)
    return notification


@router.get("/{notification_id}", response_model=Notification)
async def read_notification(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get a specific notification by id.
    """
    notification = await get_notification_by_id(db, notification_id=notification_id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    # Ensure the notification belongs to the current user
    if notification.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this notification",
        )
    return notification


@router.post("/{notification_id}/read", response_model=Notification)
async def mark_as_read(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Mark a notification as read.
    """
    notification = await get_notification_by_id(db, notification_id=notification_id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    # Ensure the notification belongs to the current user
    if notification.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to access this notification",
        )
    notification = await mark_notification_as_read(db, notification_id=notification_id)
    return notification


@router.delete("/{notification_id}", response_model=Notification)
async def delete_notification_by_id(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Delete a notification.
    """
    notification = await get_notification_by_id(db, notification_id=notification_id)
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    # Ensure the notification belongs to the current user
    if notification.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to delete this notification",
        )
    notification = await delete_notification(db, notification_id=notification_id)
    return notification


@router.get("/settings/alert", response_model=AlertSetting)
async def read_alert_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Get alert settings for the current user.
    """
    settings = await get_alert_settings(db, user_id=current_user.id)
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert settings not found",
        )
    return settings


@router.post("/settings/alert", response_model=AlertSetting)
async def create_new_alert_settings(
    settings_in: AlertSettingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Create new alert settings for the current user.
    """
    # Ensure the settings are for the current user
    if settings_in.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to create settings for another user",
        )
    
    # Check if settings already exist
    existing_settings = await get_alert_settings(db, user_id=settings_in.user_id)
    if existing_settings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Alert settings already exist for this user",
        )
        
    settings = await create_alert_settings(db, settings_in=settings_in)
    return settings


@router.put("/settings/alert", response_model=AlertSetting)
async def update_alert_settings_for_user(
    settings_in: AlertSettingUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Update alert settings for the current user.
    """
    settings = await get_alert_settings(db, user_id=current_user.id)
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert settings not found",
        )
    settings = await update_alert_settings(db, user_id=current_user.id, settings_in=settings_in)
    return settings


@router.post("/process-trade/{trade_id}", response_model=List[Notification])
async def process_notifications_for_trade(
    trade_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Process notifications for a new insider trade.
    
    This endpoint will:
    1. Check if the trade meets the criteria for notifications
    2. Find users with matching alert settings
    3. Create notifications for those users
    4. Send email notifications if enabled
    
    Only superusers can trigger this endpoint.
    """
    # Ensure only superusers can trigger this endpoint
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to process trade notifications",
        )
    
    notifications = await process_trade_notifications(db, trade_id=trade_id)
    return notifications


class BatchNotificationRequest(BaseModel):
    trade_ids: List[int]
    min_value_threshold: Optional[float] = 1000000.0


@router.post("/process-batch", response_model=Dict[str, List[Notification]])
async def process_batch_notifications_for_trades(
    request: BatchNotificationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Process notifications for multiple insider trades in batch.
    
    This endpoint will:
    1. Process each trade in the batch
    2. Check if each trade meets the criteria for notifications
    3. Find users with matching alert settings for each trade
    4. Create notifications for those users
    5. Send email notifications if enabled
    
    Only superusers can trigger this endpoint.
    """
    # Ensure only superusers can trigger this endpoint
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to process trade notifications",
        )
    
    # Process notifications for each trade in the batch
    result = await process_batch_notifications(
        db, 
        trade_ids=request.trade_ids,
        min_value_threshold=request.min_value_threshold or 1000000.0
    )
    
    # Convert integer keys to strings for JSON compatibility
    return {str(k): v for k, v in result.items()}
