"""
Scheduled task for anomaly detection
"""
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.anomaly_detection import get_anomalies
from app.services.anomaly_notifications import process_anomaly_notifications
from app.core.logging import logger


async def run_anomaly_detection() -> Dict[str, Any]:
    """
    Run anomaly detection and send notifications
    
    This function is meant to be called by a scheduled task
    
    Returns:
        Dictionary with results summary
    """
    # Get database session
    async for db in get_db():
        try:
            # Run anomaly detection
            anomaly_result = await get_anomalies(db)
            
            # Process notifications
            notification_results = await process_anomaly_notifications(db)
            
            # Count total notifications sent
            total_notifications = sum(len(notifications) for notifications in notification_results.values())
            
            # Log results
            logger.info(
                f"Anomaly detection task completed: {anomaly_result.total_anomalies_found} anomalies detected, "
                f"{total_notifications} notifications sent to {len(notification_results)} users"
            )
            
            return {
                "anomalies_detected": anomaly_result.total_anomalies_found,
                "anomalies_processed": anomaly_result.anomalies_returned,
                "users_notified": len(notification_results),
                "notifications_sent": total_notifications,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in anomaly detection task: {str(e)}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


def schedule_anomaly_detection(interval_hours: int = 24) -> None:
    """
    Schedule the anomaly detection task to run at regular intervals
    
    Args:
        interval_hours: Interval in hours between runs
    """
    async def scheduled_task():
        while True:
            await run_anomaly_detection()
            await asyncio.sleep(interval_hours * 3600)  # Convert hours to seconds
    
    # Create and start the task
    loop = asyncio.get_event_loop()
    task = loop.create_task(scheduled_task())
    
    # Keep a reference to the task to prevent it from being garbage collected
    return task
