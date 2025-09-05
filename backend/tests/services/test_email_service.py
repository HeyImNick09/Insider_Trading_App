import pytest
import os
from unittest.mock import patch, MagicMock

from app.services.email_service import EmailService
from app.core.config import settings


@pytest.mark.asyncio
async def test_send_password_reset_email():
    """Test sending password reset email"""
    with patch('app.services.email_service.FastMail') as mock_fastmail:
        mock_instance = MagicMock()
        mock_fastmail.return_value = mock_instance
        
        # Call the method
        await EmailService.send_password_reset_email(
            email_to="test@example.com",
            reset_token="test-token"
        )
        
        # Check if FastMail was instantiated with correct config
        mock_fastmail.assert_called_once()
        
        # Check if send was called
        mock_instance.send_message.assert_called_once()
        
        # Check if the message contains the right recipient
        call_args = mock_instance.send_message.call_args[0][0]
        assert call_args.recipients[0] == "test@example.com"


@pytest.mark.asyncio
async def test_send_notification_email():
    """Test sending notification email"""
    with patch('app.services.email_service.FastMail') as mock_fastmail:
        mock_instance = MagicMock()
        mock_fastmail.return_value = mock_instance
        
        notification_data = {
            "company_name": "Test Company",
            "ticker": "TEST",
            "insider_name": "John Doe",
            "transaction_type": "Purchase",
            "shares": 1000,
            "price_per_share": 50.0,
            "total_value": 50000.0,
            "filing_date": "2025-08-25"
        }
        
        # Call the method
        await EmailService.send_notification_email(
            email_to="test@example.com",
            user_name="Test User",
            notification_data=notification_data
        )
        
        # Check if FastMail was instantiated with correct config
        mock_fastmail.assert_called_once()
        
        # Check if send was called
        mock_instance.send_message.assert_called_once()
        
        # Check if the message contains the right recipient
        call_args = mock_instance.send_message.call_args[0][0]
        assert call_args.recipients[0] == "test@example.com"


@pytest.mark.asyncio
async def test_send_batch_notification_email():
    """Test sending batch notification email"""
    with patch('app.services.email_service.FastMail') as mock_fastmail:
        mock_instance = MagicMock()
        mock_fastmail.return_value = mock_instance
        
        notifications = [
            {
                "company_name": "Test Company 1",
                "ticker": "TEST1",
                "insider_name": "John Doe",
                "transaction_type": "Purchase",
                "shares": 1000,
                "price_per_share": 50.0,
                "total_value": 50000.0,
                "filing_date": "2025-08-25"
            },
            {
                "company_name": "Test Company 2",
                "ticker": "TEST2",
                "insider_name": "Jane Smith",
                "transaction_type": "Sale",
                "shares": 500,
                "price_per_share": 100.0,
                "total_value": 50000.0,
                "filing_date": "2025-08-25"
            }
        ]
        
        # Call the method
        await EmailService.send_batch_notification_email(
            email_to="test@example.com",
            user_name="Test User",
            notifications=notifications
        )
        
        # Check if FastMail was instantiated with correct config
        mock_fastmail.assert_called_once()
        
        # Check if send was called
        mock_instance.send_message.assert_called_once()
        
        # Check if the message contains the right recipient
        call_args = mock_instance.send_message.call_args[0][0]
        assert call_args.recipients[0] == "test@example.com"


@pytest.mark.asyncio
async def test_get_template_html():
    """Test template loading"""
    # Test with a known template
    template_html = await EmailService._get_template_html("password_reset.html", {
        "reset_link": "http://example.com/reset",
        "user_name": "Test User"
    })
    
    # Verify template was loaded and variables were replaced
    assert "http://example.com/reset" in template_html
    assert "Test User" in template_html
