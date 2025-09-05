"""
Scheduler for background tasks
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Callable, Awaitable, Any, Optional

from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import InsiderTrade, Filing
from app.db.session import async_session
from app.services.notifications import process_batch_notifications

logger = logging.getLogger(__name__)

# Store scheduled tasks
_scheduled_tasks: Dict[str, asyncio.Task] = {}


async def schedule_task(
    name: str,
    coro: Callable[..., Awaitable[Any]],
    *args: Any,
    **kwargs: Any
) -> None:
    """
    Schedule a task to run in the background
    
    Args:
        name: Name of the task
        coro: Coroutine to run
        args: Arguments to pass to the coroutine
        kwargs: Keyword arguments to pass to the coroutine
    """
    if name in _scheduled_tasks and not _scheduled_tasks[name].done():
        logger.warning(f"Task {name} is already scheduled and running")
        return

    task = asyncio.create_task(coro(*args, **kwargs))
    _scheduled_tasks[name] = task
    
    # Log when the task is done
    task.add_done_callback(
        lambda t: logger.info(f"Task {name} completed with result: {t.result() if not t.exception() else t.exception()}")
    )


async def process_recent_trades_notifications() -> Dict[int, List[Any]]:
    """
    Process notifications for recent trades
    
    This function:
    1. Finds trades from the last 24 hours
    2. Processes notifications for those trades
    3. Returns the results
    """
    async with async_session() as db:
        # Find trades from the last 24 hours
        yesterday = datetime.now() - timedelta(days=1)
        
        query = (
            select(InsiderTrade.id)
            .join(Filing, InsiderTrade.filing_id == Filing.id)
            .where(
                and_(
                    Filing.date_filed >= yesterday,
                    InsiderTrade.total_value >= 1000000.0  # $1M threshold
                )
            )
            .order_by(desc(InsiderTrade.total_value))
        )
        
        result = await db.execute(query)
        trade_ids = [row[0] for row in result.all()]
        
        if not trade_ids:
            logger.info("No recent significant trades found for notification processing")
            return {}
        
        logger.info(f"Processing notifications for {len(trade_ids)} recent trades")
        
        # Process notifications for these trades
        return await process_batch_notifications(db, trade_ids)


async def schedule_notification_processing(interval_minutes: int = 60) -> None:
    """
    Schedule periodic notification processing
    
    Args:
        interval_minutes: Interval in minutes between processing runs
    """
    while True:
        try:
            logger.info("Running scheduled notification processing")
            results = await process_recent_trades_notifications()
            
            notifications_count = sum(len(notifs) for notifs in results.values())
            logger.info(f"Processed {len(results)} trades, created {notifications_count} notifications")
            
        except Exception as e:
            logger.error(f"Error in scheduled notification processing: {str(e)}", exc_info=True)
        
        # Wait for the next interval
        await asyncio.sleep(interval_minutes * 60)


def start_scheduler() -> None:
    """
    Start the scheduler for background tasks
    """
    logger.info("Starting notification scheduler")
    interval = settings.NOTIFICATION_PROCESSING_INTERVAL_MINUTES
    asyncio.create_task(schedule_notification_processing(interval_minutes=interval))
