import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.services.notifications import NotificationsService
from app.db.models import User, Notification, AlertSettings, InsiderTrade


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    session = AsyncMock()
    return session


@pytest.fixture
def notifications_service(mock_db_session):
    """Create a notifications service with a mock session."""
    return NotificationsService(mock_db_session)


@pytest.mark.asyncio
async def test_get_user_notifications(notifications_service, mock_db_session):
    """Test the get_user_notifications method."""
    # Mock the query results
    mock_notifications = [
        MagicMock(
            id=1,
            user_id=1,
            trade_id=1,
            title="New Insider Trade",
            message="John Doe purchased 1000 shares of TECH",
            created_at=datetime.now(),
            is_read=False
        ),
        MagicMock(
            id=2,
            user_id=1,
            trade_id=2,
            title="Large Sale Alert",
            message="Jane Smith sold 5000 shares of HEALTH",
            created_at=datetime.now(),
            is_read=True
        )
    ]
    mock_db_session.execute.return_value.scalars.return_value.all.return_value = mock_notifications
    
    # Call the method
    result = await notifications_service.get_user_notifications(user_id=1)
    
    # Check the result
    assert len(result) == 2
    assert result[0].id == 1
    assert result[0].title == "New Insider Trade"
    assert result[0].is_read is False
    assert result[1].id == 2
    assert result[1].title == "Large Sale Alert"
    assert result[1].is_read is True


@pytest.mark.asyncio
async def test_get_notification(notifications_service, mock_db_session):
    """Test the get_notification method."""
    # Mock the query result
    mock_notification = MagicMock(
        id=1,
        user_id=1,
        trade_id=1,
        title="New Insider Trade",
        message="John Doe purchased 1000 shares of TECH",
        created_at=datetime.now(),
        is_read=False
    )
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_notification
    
    # Call the method
    result = await notifications_service.get_notification(notification_id=1, user_id=1)
    
    # Check the result
    assert result.id == 1
    assert result.title == "New Insider Trade"
    assert result.is_read is False


@pytest.mark.asyncio
async def test_mark_notification_as_read(notifications_service, mock_db_session):
    """Test the mark_notification_as_read method."""
    # Mock the query result
    mock_notification = MagicMock(
        id=1,
        user_id=1,
        trade_id=1,
        title="New Insider Trade",
        message="John Doe purchased 1000 shares of TECH",
        created_at=datetime.now(),
        is_read=False
    )
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_notification
    
    # Call the method
    result = await notifications_service.mark_notification_as_read(notification_id=1, user_id=1)
    
    # Check the result
    assert result.is_read is True
    # Verify session was committed
    mock_db_session.commit.assert_called_once()


@pytest.mark.asyncio
async def test_delete_notification(notifications_service, mock_db_session):
    """Test the delete_notification method."""
    # Mock the query result
    mock_notification = MagicMock(
        id=1,
        user_id=1,
        trade_id=1,
        title="New Insider Trade",
        message="John Doe purchased 1000 shares of TECH",
        created_at=datetime.now(),
        is_read=False
    )
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_notification
    
    # Call the method
    result = await notifications_service.delete_notification(notification_id=1, user_id=1)
    
    # Check the result
    assert result is True
    # Verify notification was deleted and session was committed
    mock_db_session.delete.assert_called_once_with(mock_notification)
    mock_db_session.commit.assert_called_once()


@pytest.mark.asyncio
async def test_get_alert_settings(notifications_service, mock_db_session):
    """Test the get_alert_settings method."""
    # Mock the query result
    mock_settings = MagicMock(
        id=1,
        user_id=1,
        min_trade_value=100000,
        sectors=["Technology", "Healthcare"],
        email_alerts=True,
        browser_alerts=True
    )
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_settings
    
    # Call the method
    result = await notifications_service.get_alert_settings(user_id=1)
    
    # Check the result
    assert result.id == 1
    assert result.min_trade_value == 100000
    assert "Technology" in result.sectors
    assert "Healthcare" in result.sectors
    assert result.email_alerts is True
    assert result.browser_alerts is True


@pytest.mark.asyncio
async def test_update_alert_settings(notifications_service, mock_db_session):
    """Test the update_alert_settings method."""
    # Mock the query result for existing settings
    mock_settings = MagicMock(
        id=1,
        user_id=1,
        min_trade_value=100000,
        sectors=["Technology", "Healthcare"],
        email_alerts=True,
        browser_alerts=True
    )
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = mock_settings
    
    # Call the method with updated settings
    updated_settings = {
        "min_trade_value": 200000,
        "sectors": ["Technology", "Real Estate"],
        "email_alerts": False,
        "browser_alerts": True
    }
    result = await notifications_service.update_alert_settings(user_id=1, settings=updated_settings)
    
    # Check the result
    assert result.min_trade_value == 200000
    assert "Technology" in result.sectors
    assert "Real Estate" in result.sectors
    assert "Healthcare" not in result.sectors
    assert result.email_alerts is False
    assert result.browser_alerts is True
    # Verify session was committed
    mock_db_session.commit.assert_called_once()


@pytest.mark.asyncio
async def test_create_notification(notifications_service, mock_db_session):
    """Test the create_notification method."""
    # Call the method
    notification_data = {
        "user_id": 1,
        "trade_id": 1,
        "title": "New Insider Trade",
        "message": "John Doe purchased 1000 shares of TECH"
    }
    result = await notifications_service.create_notification(**notification_data)
    
    # Check that add was called and session was committed
    assert mock_db_session.add.called
    mock_db_session.commit.assert_called_once()
    mock_db_session.refresh.assert_called_once()


@pytest.mark.asyncio
async def test_process_trade_notification(notifications_service, mock_db_session):
    """Test the process_trade_notification method."""
    # Mock the trade
    mock_trade = MagicMock(
        id=1,
        insider_id=1,
        company_id=1,
        transaction_date=datetime.now(),
        transaction_type="PURCHASE",
        shares=1000,
        price_per_share=100.0,
        total_value=100000.0,
        insider=MagicMock(name="John Doe"),
        company=MagicMock(name="Tech Corp", ticker="TECH", sector="Technology")
    )
    
    # Mock the users with matching alert settings
    mock_user = MagicMock(
        id=1,
        email="user@example.com",
        full_name="Test User",
        alert_settings=MagicMock(
            min_trade_value=50000,
            sectors=["Technology"],
            email_alerts=True,
            browser_alerts=True
        )
    )
    mock_db_session.execute.return_value.scalars.return_value.all.return_value = [mock_user]
    
    # Mock the create_notification method
    with patch.object(notifications_service, 'create_notification') as mock_create:
        mock_create.return_value = MagicMock(id=1)
        
        # Mock the send_email_notification method
        with patch.object(notifications_service, 'send_email_notification') as mock_email:
            mock_email.return_value = True
            
            # Call the method
            await notifications_service.process_trade_notification(trade=mock_trade)
            
            # Verify create_notification was called
            mock_create.assert_called_once()
            
            # Verify send_email_notification was called
            mock_email.assert_called_once()
