import os
import logging
from typing import List, Optional
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr
from app.core.config import settings

logger = logging.getLogger(__name__)

# Email configuration
email_config = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_TLS=settings.MAIL_TLS,
    MAIL_SSL=settings.MAIL_SSL,
    USE_CREDENTIALS=settings.MAIL_USE_CREDENTIALS,
    VALIDATE_CERTS=settings.MAIL_VALIDATE_CERTS,
    TEMPLATE_FOLDER=os.path.join(os.path.dirname(__file__), "../templates/email")
)

class EmailService:
    """Service for sending emails."""
    
    @staticmethod
    async def send_email(
        email_to: List[EmailStr],
        subject: str,
        body: str,
        template_name: Optional[str] = None,
        template_body: Optional[dict] = None
    ) -> bool:
        """
        Send an email to the specified recipients.
        
        Args:
            email_to: List of recipient email addresses
            subject: Email subject
            body: Plain text email body (used if template_name is None)
            template_name: Optional name of the template to use
            template_body: Optional dictionary of variables to pass to the template
            
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        try:
            if not email_to:
                logger.warning("No recipients provided for email")
                return False
                
            message = MessageSchema(
                subject=subject,
                recipients=email_to,
                body=body,
                subtype="html"
            )
            
            # Use template if provided
            if template_name and template_body:
                message.template_body = template_body
                
            fm = FastMail(email_config)
            
            if template_name:
                await fm.send_message(message, template_name=template_name)
            else:
                await fm.send_message(message)
                
            logger.info(f"Email sent successfully to {', '.join(email_to)}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    @staticmethod
    async def send_password_reset_email(email_to: EmailStr, reset_token: str) -> bool:
        """
        Send a password reset email with a token.
        
        Args:
            email_to: Recipient email address
            reset_token: Password reset token
            
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        reset_link = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
        
        template_body = {
            "reset_link": reset_link,
            "username": email_to.split("@")[0],
            "company_name": "Insider Trading Detection",
            "support_email": settings.SUPPORT_EMAIL,
        }
        
        return await EmailService.send_email(
            email_to=[email_to],
            subject="Password Reset Request",
            body=f"Click here to reset your password: {reset_link}",
            template_name="password_reset.html",
            template_body=template_body
        )
    
    @staticmethod
    async def send_notification_email(
        email_to: EmailStr,
        notification_data: dict,
        user_name: str
    ) -> bool:
        """
        Send an email notification about insider trading activity.
        
        Args:
            email_to: Recipient email address
            notification_data: Dictionary containing notification details
            user_name: Name of the user receiving the notification
            
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        template_body = {
            "user_name": user_name,
            "company_name": notification_data.get("company_name", ""),
            "insider_name": notification_data.get("insider_name", ""),
            "transaction_type": notification_data.get("transaction_type", ""),
            "shares": notification_data.get("shares", 0),
            "price_per_share": notification_data.get("price_per_share", 0),
            "total_value": notification_data.get("total_value", 0),
            "filing_date": notification_data.get("filing_date", ""),
            "dashboard_link": f"{settings.FRONTEND_URL}/dashboard",
            "company_name": "Insider Trading Detection",
        }
        
        subject = f"Insider Trading Alert: {notification_data.get('company_name')} - {notification_data.get('transaction_type')}"
        
        return await EmailService.send_email(
            email_to=[email_to],
            subject=subject,
            body=f"New insider trading activity detected for {notification_data.get('company_name')}",
            template_name="notification_alert.html",
            template_body=template_body
        )
    
    @staticmethod
    async def send_batch_notification_email(
        email_to: EmailStr,
        notifications: List[dict],
        user_name: str
    ) -> bool:
        """
        Send a batch email with multiple insider trading notifications.
        
        Args:
            email_to: Recipient email address
            notifications: List of notification dictionaries
            user_name: Name of the user receiving the notifications
            
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        template_body = {
            "user_name": user_name,
            "notifications": notifications,
            "notification_count": len(notifications),
            "dashboard_link": f"{settings.FRONTEND_URL}/dashboard",
            "company_name": "Insider Trading Detection",
        }
        
        subject = f"Insider Trading Daily Digest: {len(notifications)} New Alerts"
        
        return await EmailService.send_email(
            email_to=[email_to],
            subject=subject,
            body=f"You have {len(notifications)} new insider trading alerts",
            template_name="batch_notification.html",
            template_body=template_body
        )
