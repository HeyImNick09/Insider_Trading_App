"""
Anomaly notification service for alerting users about detected anomalies
"""
from typing import List, Dict, Any, Optional
from datetime import datetime

from sqlalchemy import select, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import Notification, AlertSetting, User, InsiderTrade
from app.schemas.trading import NotificationCreate
from app.schemas.anomalies import TradeAnomaly, AnomalySeverity, AnomalyType
from app.services.notifications import create_notification, send_email_notification
from app.services.anomaly_detection import get_anomalies


async def create_anomaly_notification(
    db: AsyncSession, 
    user_id: int,
    anomaly: TradeAnomaly
) -> Notification:
    """
    Create a notification for an anomaly
    """
    # Format the notification message based on anomaly type
    if anomaly.anomaly_type == AnomalyType.VOLUME:
        title = f"Volume Anomaly: {anomaly.company_name} ({anomaly.anomaly_score.severity})"
        message = (
            f"Unusual trading volume detected for {anomaly.company_name} by {anomaly.insider_name}. "
            f"A {anomaly.transaction_type.value.lower()} of {anomaly.shares_traded:,} shares "
            f"(${anomaly.total_value:,.2f}) on {anomaly.transaction_date} "
            f"is {anomaly.anomaly_score.description}."
        )
    elif anomaly.anomaly_type == AnomalyType.TIMING:
        title = f"Timing Anomaly: {anomaly.company_name} ({anomaly.anomaly_score.severity})"
        message = (
            f"Unusual trading timing detected for {anomaly.company_name} by {anomaly.insider_name}. "
            f"A {anomaly.transaction_type.value.lower()} of {anomaly.shares_traded:,} shares "
            f"(${anomaly.total_value:,.2f}) on {anomaly.transaction_date} "
            f"is {anomaly.anomaly_score.description}."
        )
    elif anomaly.anomaly_type == AnomalyType.CLUSTER:
        title = f"Cluster Anomaly: {anomaly.company_name} ({anomaly.anomaly_score.severity})"
        message = (
            f"Unusual cluster of related trades detected involving {anomaly.company_name}. "
            f"A {anomaly.transaction_type.value.lower()} by {anomaly.insider_name} of {anomaly.shares_traded:,} shares "
            f"(${anomaly.total_value:,.2f}) on {anomaly.transaction_date} "
            f"is part of {anomaly.anomaly_score.description}."
        )
    else:
        title = f"Trading Anomaly: {anomaly.company_name} ({anomaly.anomaly_score.severity})"
        message = (
            f"Unusual trading pattern detected for {anomaly.company_name} by {anomaly.insider_name}. "
            f"A {anomaly.transaction_type.value.lower()} of {anomaly.shares_traded:,} shares "
            f"(${anomaly.total_value:,.2f}) on {anomaly.transaction_date} "
            f"is {anomaly.anomaly_score.description}."
        )
    
    # Create notification object
    notification_data = NotificationCreate(
        user_id=user_id,
        trade_id=anomaly.trade_id,
        title=title,
        message=message
    )
    
    # Create the notification
    notification = await create_notification(db, notification_data)
    return notification


async def process_anomaly_notifications(
    db: AsyncSession,
    min_severity: AnomalySeverity = AnomalySeverity.MEDIUM
) -> Dict[int, List[Notification]]:
    """
    Process notifications for all detected anomalies
    
    Args:
        db: Database session
        min_severity: Minimum severity level for notifications
        
    Returns:
        Dictionary mapping user IDs to lists of created notifications
    """
    # Get all anomalies
    anomaly_result = await get_anomalies(
        db=db,
        min_severity=min_severity
    )
    
    if not anomaly_result.anomalies:
        return {}
    
    # Get all users with alert settings
    alert_settings_query = select(AlertSetting)
    alert_settings_result = await db.execute(alert_settings_query)
    alert_settings = alert_settings_result.scalars().all()
    
    if not alert_settings:
        return {}
    
    # Create notifications for each user based on their settings
    results = {}
    
    for settings in alert_settings:
        user_id = settings.user_id
        user_notifications = []
        
        for anomaly in anomaly_result.anomalies:
            # Skip if anomaly value is below user's threshold
            if anomaly.total_value < settings.min_trade_value:
                continue
                
            # Skip if user has sector filters and this sector doesn't match
            if settings.sectors and hasattr(anomaly, 'company') and hasattr(anomaly.company, 'sector'):
                if anomaly.company.sector not in settings.sectors:
                    continue
            
            # Create notification for this anomaly
            notification = await create_anomaly_notification(db, user_id, anomaly)
            user_notifications.append(notification)
            
            # Send email if enabled
            if settings.email_alerts:
                user_query = select(User).where(User.id == user_id)
                user_result = await db.execute(user_query)
                user = user_result.scalars().first()
                
                trade_query = select(InsiderTrade).where(InsiderTrade.id == anomaly.trade_id)
                trade_result = await db.execute(trade_query)
                trade = trade_result.scalars().first()
                
                if user and user.email and trade:
                    await send_email_notification(user, trade, notification)
        
        if user_notifications:
            results[user_id] = user_notifications
    
    return results


async def send_anomaly_digest_email(
    db: AsyncSession,
    user_id: int,
    anomalies: List[TradeAnomaly]
) -> bool:
    """
    Send a digest email with multiple anomalies to a user
    
    Args:
        db: Database session
        user_id: ID of the user to send the digest to
        anomalies: List of anomalies to include in the digest
        
    Returns:
        Boolean indicating if the email was sent successfully
    """
    from app.services.email_service import EmailService
    
    try:
        # Get the user
        user_query = select(User).where(User.id == user_id)
        user_result = await db.execute(user_query)
        user = user_result.scalars().first()
        
        if not user or not user.email:
            return False
        
        # Prepare anomaly data for email template
        anomaly_data_list = []
        for anomaly in anomalies:
            anomaly_data = {
                "company_name": anomaly.company_name,
                "insider_name": anomaly.insider_name,
                "transaction_type": anomaly.transaction_type.value,
                "shares_traded": anomaly.shares_traded,
                "total_value": anomaly.total_value,
                "transaction_date": anomaly.transaction_date.strftime("%Y-%m-%d"),
                "anomaly_type": anomaly.anomaly_type.value,
                "severity": anomaly.anomaly_score.severity.value,
                "score": anomaly.anomaly_score.score,
                "description": anomaly.anomaly_score.description
            }
            anomaly_data_list.append(anomaly_data)
        
        # Get user's full name or use email as fallback
        user_name = f"{user.first_name} {user.last_name}" if hasattr(user, 'first_name') and user.first_name else user.email.split('@')[0]
        
        # Send digest email using EmailService
        result = await EmailService.send_anomaly_digest_email(
            email_to=user.email,
            anomalies=anomaly_data_list,
            user_name=user_name
        )
        
        return result
        
    except Exception as e:
        # Log the error
        print(f"Error sending anomaly digest email: {str(e)}")
        return False


async def schedule_anomaly_detection_and_notifications(db: AsyncSession) -> Dict[str, Any]:
    """
    Schedule and run anomaly detection and send notifications
    
    This function is meant to be called by a scheduled task
    
    Args:
        db: Database session
        
    Returns:
        Dictionary with results summary
    """
    # Run anomaly detection
    anomaly_result = await get_anomalies(db)
    
    # Process notifications
    notification_results = await process_anomaly_notifications(db)
    
    # Count total notifications sent
    total_notifications = sum(len(notifications) for notifications in notification_results.values())
    
    return {
        "anomalies_detected": anomaly_result.total_anomalies_found,
        "anomalies_processed": anomaly_result.anomalies_returned,
        "users_notified": len(notification_results),
        "notifications_sent": total_notifications,
        "timestamp": datetime.now().isoformat()
    }
