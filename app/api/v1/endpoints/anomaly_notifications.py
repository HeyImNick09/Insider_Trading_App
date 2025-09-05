"""
API endpoints for anomaly notifications
"""
from typing import Dict, Any, List

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.db.models import User
from app.schemas.anomalies import AnomalyDetectionResult, AnomalySeverity, AnomalyType
from app.schemas.trading import NotificationResponse
from app.services.anomaly_notifications import (
    process_anomaly_notifications,
    schedule_anomaly_detection_and_notifications,
    send_anomaly_digest_email
)
from app.services.anomaly_detection import get_anomalies


router = APIRouter()


@router.get("/", response_model=Dict[str, Any])
async def get_anomaly_notifications_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get status of anomaly notifications for the current user
    """
    # Get user's notification settings
    from app.services.notifications import get_alert_settings
    
    alert_settings = await get_alert_settings(db, current_user.id)
    
    if not alert_settings:
        raise HTTPException(
            status_code=404,
            detail="Alert settings not found. Please configure your notification preferences."
        )
    
    # Get anomaly counts
    anomaly_result = await get_anomalies(db)
    
    # Get user's anomaly notifications
    from app.services.notifications import get_user_notifications
    
    notifications = await get_user_notifications(
        db, 
        user_id=current_user.id, 
        skip=0, 
        limit=10,
        include_trade_data=True
    )
    
    # Filter to only include anomaly notifications
    anomaly_notifications = [
        n for n in notifications 
        if n.title and any(keyword in n.title.lower() for keyword in ["anomaly", "unusual"])
    ]
    
    return {
        "alert_settings": {
            "email_alerts": alert_settings.email_alerts,
            "min_trade_value": alert_settings.min_trade_value,
            "sectors": alert_settings.sectors
        },
        "anomaly_counts": {
            "total": anomaly_result.total_anomalies_found,
            "critical": len([a for a in anomaly_result.anomalies if a.anomaly_score.severity == AnomalySeverity.CRITICAL]),
            "high": len([a for a in anomaly_result.anomalies if a.anomaly_score.severity == AnomalySeverity.HIGH]),
            "medium": len([a for a in anomaly_result.anomalies if a.anomaly_score.severity == AnomalySeverity.MEDIUM]),
            "low": len([a for a in anomaly_result.anomalies if a.anomaly_score.severity == AnomalySeverity.LOW])
        },
        "recent_notifications": [notification.dict() for notification in anomaly_notifications[:5]]
    }


@router.post("/process", response_model=Dict[str, Any])
async def process_anomalies_and_notify(
    background_tasks: BackgroundTasks,
    min_severity: AnomalySeverity = AnomalySeverity.MEDIUM,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Process anomalies and send notifications
    
    This endpoint is for manual triggering of anomaly detection and notifications
    """
    # Check if user is admin
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Only administrators can manually trigger anomaly processing"
        )
    
    # Run in background to avoid timeout
    background_tasks.add_task(schedule_anomaly_detection_and_notifications, db)
    
    return {
        "message": "Anomaly detection and notification processing has been scheduled",
        "status": "processing"
    }


@router.get("/digest", response_model=Dict[str, Any])
async def get_anomaly_digest(
    background_tasks: BackgroundTasks,
    min_severity: AnomalySeverity = Query(AnomalySeverity.MEDIUM, description="Minimum severity level for anomalies"),
    anomaly_types: List[AnomalyType] = Query(None, description="Filter by anomaly types"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a digest of anomalies and optionally send as email
    """
    # Get anomalies
    anomaly_result = await get_anomalies(
        db=db,
        min_severity=min_severity,
        anomaly_types=anomaly_types
    )
    
    # Send digest email in background
    if anomaly_result.anomalies:
        background_tasks.add_task(
            send_anomaly_digest_email,
            db=db,
            user_id=current_user.id,
            anomalies=anomaly_result.anomalies
        )
    
    return {
        "message": f"Digest with {len(anomaly_result.anomalies)} anomalies has been prepared",
        "anomalies_count": len(anomaly_result.anomalies),
        "email_scheduled": len(anomaly_result.anomalies) > 0,
        "anomaly_types": {
            anomaly_type.value: len([a for a in anomaly_result.anomalies if a.anomaly_type == anomaly_type])
            for anomaly_type in AnomalyType
            if len([a for a in anomaly_result.anomalies if a.anomaly_type == anomaly_type]) > 0
        }
    }
