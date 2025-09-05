"""
Error handling service for centralized error reporting
"""
import sys
import traceback
import logging
from typing import Dict, Any, Optional, Union
from datetime import datetime

from fastapi import Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.crud_error import error_report
from app.schemas.error import ErrorReportCreate
from app.db.session import get_db_session

logger = logging.getLogger(__name__)


class ErrorHandler:
    """
    Centralized error handling service
    """
    
    def __init__(self):
        """
        Initialize error handler
        """
        self.environment = "production"
        self.version = "1.0.0"
        
    async def report_error(
        self,
        error: Union[Exception, str],
        component: str,
        severity: str = "medium",
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        request: Optional[Request] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Report an error to the database
        
        Args:
            error: Exception or error message
            component: Component where the error occurred
            severity: Error severity (critical, high, medium, low)
            user_id: User ID if available
            session_id: Session ID if available
            request: FastAPI request if available
            context: Additional context information
            
        Returns:
            Error report ID
        """
        # Extract error information
        if isinstance(error, Exception):
            error_type = error.__class__.__name__
            error_message = str(error)
            stack_trace = "".join(traceback.format_exception(
                type(error), error, error.__traceback__
            ))
        else:
            error_type = "GenericError"
            error_message = str(error)
            stack_trace = "".join(traceback.format_stack())
            
        # Log the error
        logger.error(
            f"Error in {component}: {error_type} - {error_message}",
            exc_info=isinstance(error, Exception) and error or None,
            extra={
                "component": component,
                "severity": severity,
                "user_id": user_id,
                "session_id": session_id,
            }
        )
        
        # Extract request information if available
        request_path = None
        request_method = None
        request_params = None
        request_headers = None
        ip_address = None
        browser = None
        os = None
        device = None
        
        if request:
            request_path = str(request.url.path)
            request_method = request.method
            
            # Extract query params and JSON body if available
            request_params = {}
            if request.query_params:
                request_params["query"] = dict(request.query_params)
                
            # Extract headers (excluding sensitive ones)
            request_headers = {}
            for key, value in request.headers.items():
                if key.lower() not in ["authorization", "cookie", "x-api-key"]:
                    request_headers[key] = value
                    
            # Extract client information
            ip_address = request.client.host if request.client else None
            user_agent = request.headers.get("user-agent", "")
            
            # Simple user agent parsing
            if "mozilla" in user_agent.lower():
                browser = "Web Browser"
                if "chrome" in user_agent.lower():
                    browser = "Chrome"
                elif "firefox" in user_agent.lower():
                    browser = "Firefox"
                elif "safari" in user_agent.lower():
                    browser = "Safari"
                elif "edge" in user_agent.lower():
                    browser = "Edge"
                    
            if "windows" in user_agent.lower():
                os = "Windows"
            elif "mac" in user_agent.lower():
                os = "macOS"
            elif "linux" in user_agent.lower():
                os = "Linux"
            elif "android" in user_agent.lower():
                os = "Android"
            elif "ios" in user_agent.lower() or "iphone" in user_agent.lower():
                os = "iOS"
                
            if "mobile" in user_agent.lower():
                device = "Mobile"
            elif "tablet" in user_agent.lower():
                device = "Tablet"
            else:
                device = "Desktop"
        
        # Create error report
        error_data = ErrorReportCreate(
            error_type=error_type,
            error_message=error_message,
            stack_trace=stack_trace,
            component=component,
            severity=severity,
            user_id=user_id,
            session_id=session_id,
            request_path=request_path,
            request_method=request_method,
            request_params=request_params,
            request_headers=request_headers,
            environment=self.environment,
            version=self.version,
            browser=browser,
            os=os,
            device=device,
            ip_address=ip_address,
        )
        
        # Save to database
        try:
            async with get_db_session() as db:
                error_obj = await error_report.create(db, obj_in=error_data)
                return error_obj.id
        except Exception as db_error:
            # If we can't save to the database, just log the error
            logger.error(
                f"Failed to save error report to database: {str(db_error)}",
                exc_info=db_error,
            )
            return "error-report-failed"
            
    async def handle_exception(
        self,
        error: Exception,
        component: str,
        severity: str = "high",
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        request: Optional[Request] = None,
    ) -> None:
        """
        Handle an exception - report it and optionally re-raise
        
        Args:
            error: Exception to handle
            component: Component where the error occurred
            severity: Error severity
            user_id: User ID if available
            session_id: Session ID if available
            request: FastAPI request if available
            
        Raises:
            The original exception after reporting it
        """
        await self.report_error(
            error=error,
            component=component,
            severity=severity,
            user_id=user_id,
            session_id=session_id,
            request=request,
        )
        
    async def handle_request_exception(
        self,
        request: Request,
        error: Exception,
        user_id: Optional[int] = None,
    ) -> None:
        """
        Handle an exception that occurred during a request
        
        Args:
            request: FastAPI request
            error: Exception that occurred
            user_id: User ID if available
        """
        # Determine severity based on error type
        severity = "medium"
        if isinstance(error, HTTPException):
            if error.status_code >= 500:
                severity = "high"
            elif error.status_code >= 400:
                severity = "medium"
            else:
                severity = "low"
        else:
            severity = "high"
            
        # Determine component based on request path
        path = request.url.path
        component = "API"
        
        if "/v1/" in path:
            component = "API v1"
            
        if "/auth/" in path:
            component = "Authentication"
        elif "/users/" in path:
            component = "User Management"
        elif "/filings/" in path:
            component = "Filings"
        elif "/trades/" in path:
            component = "Trades"
        elif "/analytics/" in path:
            component = "Analytics"
        elif "/anomalies/" in path:
            component = "Anomaly Detection"
            
        # Report the error
        await self.report_error(
            error=error,
            component=component,
            severity=severity,
            user_id=user_id,
            request=request,
        )


# Create a singleton instance
error_handler = ErrorHandler()
