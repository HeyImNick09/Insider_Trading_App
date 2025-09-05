"""
Notifications service for handling user notifications
"""
from typing import List, Optional, Dict, Any
from datetime import datetime

from sqlalchemy import select, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import Notification, AlertSetting, User, InsiderTrade, Filing, Company, TransactionTypeEnum
from app.schemas.trading import NotificationCreate, AlertSettingCreate, AlertSettingUpdate
from app.services.email_service import EmailService


async def get_notification_by_id(db: AsyncSession, notification_id: int) -> Optional[Notification]:
    """
    Get a notification by ID with related trade
    """
    query = (
        select(Notification)
        .options(joinedload(Notification.trade))
        .where(Notification.id == notification_id)
    )
    result = await db.execute(query)
    return result.scalars().first()


async def get_notifications(
    db: AsyncSession, 
    user_id: int,
    skip: int = 0, 
    limit: int = 100,
    unread_only: bool = False
) -> List[Notification]:
    """
    Get notifications for a user with optional filters
    """
    query = (
        select(Notification)
        .options(joinedload(Notification.trade))
        .where(Notification.user_id == user_id)
    )
    
    if unread_only:
        query = query.where(Notification.is_read == False)
    
    query = query.order_by(desc(Notification.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


async def create_notification(db: AsyncSession, notification_in: NotificationCreate) -> Notification:
    """
    Create a new notification
    """
    db_notification = Notification(
        user_id=notification_in.user_id,
        trade_id=notification_in.trade_id,
        title=notification_in.title,
        message=notification_in.message,
        is_read=False
    )
    db.add(db_notification)
    await db.commit()
    await db.refresh(db_notification)
    return db_notification


async def mark_notification_as_read(db: AsyncSession, notification_id: int) -> Optional[Notification]:
    """
    Mark a notification as read
    """
    notification = await get_notification_by_id(db, notification_id)
    if not notification:
        return None
    
    notification.is_read = True
    await db.commit()
    await db.refresh(notification)
    return notification


async def delete_notification(db: AsyncSession, notification_id: int) -> Optional[Notification]:
    """
    Delete a notification
    """
    notification = await get_notification_by_id(db, notification_id)
    if not notification:
        return None
    
    await db.delete(notification)
    await db.commit()
    return notification


async def get_alert_settings(db: AsyncSession, user_id: int) -> Optional[AlertSetting]:
    """
    Get alert settings for a user
    """
    query = select(AlertSetting).where(AlertSetting.user_id == user_id)
    result = await db.execute(query)
    return result.scalars().first()


async def create_alert_settings(db: AsyncSession, settings_in: AlertSettingCreate) -> AlertSetting:
    """
    Create new alert settings for a user
    """
    db_settings = AlertSetting(
        user_id=settings_in.user_id,
        min_trade_value=settings_in.min_trade_value,
        sectors=settings_in.sectors,
        email_alerts=settings_in.email_alerts,
        browser_alerts=settings_in.browser_alerts
    )
    db.add(db_settings)
    await db.commit()
    await db.refresh(db_settings)
    return db_settings


async def update_alert_settings(
    db: AsyncSession, user_id: int, settings_in: AlertSettingUpdate
) -> Optional[AlertSetting]:
    """
    Update alert settings for a user
    """
    settings = await get_alert_settings(db, user_id)
    if not settings:
        return None
    
    update_data = settings_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(settings, field, value)
    
    await db.commit()
    await db.refresh(settings)
    return settings


async def process_trade_notifications(db: AsyncSession, trade_id: int) -> List[Notification]:
    """
    Process notifications for a new trade
    
    Args:
        db: Database session
        trade_id: ID of the trade to process notifications for
        
    Returns:
        List of created notifications
    """
    # Get the trade with related filing and company
    trade_query = (
        select(InsiderTrade)
        .options(
            joinedload(InsiderTrade.filing),
            joinedload(InsiderTrade.company),
            joinedload(InsiderTrade.insider)
        )
        .where(InsiderTrade.id == trade_id)
    )
    trade_result = await db.execute(trade_query)
    trade = trade_result.scalars().first()
    
    if not trade:
        return []
    
    # Get the company and sector
    company = trade.company
    sector = company.sector
    transaction_value = float(trade.total_value) if trade.total_value else 0.0
    
    # Find users with alert settings that match this trade
    alert_settings_query = (
        select(AlertSetting)
        .where(
            and_(
                AlertSetting.min_trade_value <= transaction_value,
                or_(
                    AlertSetting.sectors.contains([sector]),
                    AlertSetting.sectors == None  # None means all sectors
                )
            )
        )
    )
    alert_settings_result = await db.execute(alert_settings_query)
    matching_settings = alert_settings_result.scalars().all()
    
    # Create notifications for each matching user
    notifications = []
    
    for settings in matching_settings:
        # Format the notification message
        insider_name = trade.insider.name if trade.insider else "Unknown Insider"
        transaction_type = "purchase" if trade.transaction_type == TransactionTypeEnum.PURCHASE else "sale"
        value_formatted = f"${transaction_value:,.2f}"
        
        title = f"Large {sector} {transaction_type} by {insider_name}"
        message = (
            f"A significant insider {transaction_type} of {value_formatted} was reported "
            f"at {company.name} ({company.ticker}) in the {sector} sector. "
            f"Transaction date: {trade.transaction_date}."
        )
        
        # Create notification object
        notification_data = NotificationCreate(
            user_id=settings.user_id,
            trade_id=trade_id,
            title=title,
            message=message
        )
        
        notification = await create_notification(db, notification_data)
        notifications.append(notification)
        
        # Send email if enabled
        if settings.email_alerts:
            user_query = select(User).where(User.id == settings.user_id)
            user_result = await db.execute(user_query)
            user = user_result.scalars().first()
            
            if user and user.email:
                await send_email_notification(user, trade, notification)
    
    return notifications


async def send_email_notification(
    user: User, 
    trade: InsiderTrade, 
    notification: Notification
) -> bool:
    """
    Send an email notification to a user about an insider trade
    
    Args:
        user: User to send the notification to
        trade: Transaction that triggered the notification
        notification: Notification object with details
        
    Returns:
        Boolean indicating if the email was sent successfully
    """
    try:
        company = trade.company
        insider = trade.insider
        
        # Prepare notification data for email template
        notification_data = {
            "company_name": company.name,
            "company_ticker": company.ticker,
            "insider_name": insider.name if insider else "Unknown Insider",
            "insider_title": insider.title if insider and hasattr(insider, 'title') else "",
            "transaction_type": "Purchase" if trade.transaction_type == TransactionTypeEnum.PURCHASE else "Sale",
            "shares": trade.shares_traded,
            "price_per_share": float(trade.price_per_share) if trade.price_per_share else 0.0,
            "total_value": float(trade.total_value) if trade.total_value else 0.0,
            "filing_date": trade.filing.filing_date.strftime("%Y-%m-%d") if trade.filing and trade.filing.filing_date else "",
            "transaction_date": trade.transaction_date.strftime("%Y-%m-%d") if trade.transaction_date else ""
        }
        
        # Get user's full name or use email as fallback
        user_name = f"{user.first_name} {user.last_name}" if hasattr(user, 'first_name') and user.first_name else user.email.split('@')[0]
        
        # Send email using EmailService
        result = await EmailService.send_notification_email(
            email_to=user.email,
            notification_data=notification_data,
            user_name=user_name
        )
        
        return result
        
    except Exception as e:
        # Log the error
        print(f"Error sending email notification: {str(e)}")
        return False


async def process_batch_notifications(
    db: AsyncSession, 
    trade_ids: List[int],
    min_value_threshold: float = 1000000.0  # Default $1M threshold
) -> Dict[int, List[Notification]]:
    """
    Process notifications for multiple trades in batch
    
    Args:
        db: Database session
        trade_ids: List of trade IDs to process notifications for
        min_value_threshold: Minimum trade value to trigger notifications
        
    Returns:
        Dictionary mapping trade IDs to lists of created notifications
    """
    # Initialize results dictionary
    results = {}
    
    # Process each trade
    for trade_id in trade_ids:
        # Get the trade
        trade_query = (
            select(InsiderTrade)
            .where(InsiderTrade.id == trade_id)
        )
        trade_result = await db.execute(trade_query)
        trade = trade_result.scalars().first()
        
        # Skip if trade not found or below threshold
        if not trade or trade.total_value < min_value_threshold:
            results[trade_id] = []
            continue
        
        # Process notifications for this trade
        notifications = await process_trade_notifications(db, trade_id)
        results[trade_id] = notifications
    
    return results


async def send_batch_email_notifications(
    db: AsyncSession,
    user_id: int,
    notification_ids: List[int]
) -> bool:
    """
    Send a batch email with multiple notifications to a user
    
    Args:
        db: Database session
        user_id: ID of the user to send notifications to
        notification_ids: List of notification IDs to include in the email
        
    Returns:
        Boolean indicating if the email was sent successfully
    """
    try:
        # Get the user
        user_query = select(User).where(User.id == user_id)
        user_result = await db.execute(user_query)
        user = user_result.scalars().first()
        
        if not user or not user.email:
            return False
            
        # Get all notifications with their trades
        notifications_query = (
            select(Notification)
            .options(
                joinedload(Notification.trade)
                .joinedload(InsiderTrade.company),
                joinedload(Notification.trade)
                .joinedload(InsiderTrade.insider),
                joinedload(Notification.trade)
                .joinedload(InsiderTrade.filing)
            )
            .where(Notification.id.in_(notification_ids))
        )
        notifications_result = await db.execute(notifications_query)
        notifications = notifications_result.scalars().all()
        
        if not notifications:
            return False
            
        # Prepare notification data for email template
        notification_data_list = []
        for notification in notifications:
            trade = notification.trade
            company = trade.company if trade else None
            insider = trade.insider if trade else None
            filing = trade.filing if trade else None
            
            if not trade or not company:
                continue
                
            notification_data = {
                "company_name": company.name,
                "company_ticker": company.ticker,
                "insider_name": insider.name if insider else "Unknown Insider",
                "insider_title": insider.title if insider and hasattr(insider, 'title') else "",
                "transaction_type": "Purchase" if trade.transaction_type == TransactionTypeEnum.PURCHASE else "Sale",
                "shares": trade.shares_traded,
                "price_per_share": float(trade.price_per_share) if trade.price_per_share else 0.0,
                "total_value": float(trade.total_value) if trade.total_value else 0.0,
                "filing_date": filing.filing_date.strftime("%Y-%m-%d") if filing and filing.filing_date else "",
                "transaction_date": trade.transaction_date.strftime("%Y-%m-%d") if trade.transaction_date else ""
            }
            
            notification_data_list.append(notification_data)
        
        # Get user's full name or use email as fallback
        user_name = f"{user.first_name} {user.last_name}" if hasattr(user, 'first_name') and user.first_name else user.email.split('@')[0]
        
        # Send batch email using EmailService
        result = await EmailService.send_batch_notification_email(
            email_to=user.email,
            notifications=notification_data_list,
            user_name=user_name
        )
        
        return result
        
    except Exception as e:
        # Log the error
        print(f"Error sending batch email notifications: {str(e)}")
        return False
