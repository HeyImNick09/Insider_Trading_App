"""
Logging and auditing configuration for tracking system activity
"""
import json
import logging
import sys
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, Any, Optional, List, Union

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings

# Configure root logger
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(settings.LOG_FILE),
    ],
)

# Create logger
logger = logging.getLogger("app")


class AuditEventType(str, Enum):
    """
    Audit event types for tracking system activity
    """
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_CREATED = "user_created"
    USER_UPDATED = "user_updated"
    USER_DELETED = "user_deleted"
    PERMISSION_GRANTED = "permission_granted"
    PERMISSION_REVOKED = "permission_revoked"
    API_KEY_CREATED = "api_key_created"
    API_KEY_REVOKED = "api_key_revoked"
    DATA_ACCESSED = "data_accessed"
    DATA_CREATED = "data_created"
    DATA_UPDATED = "data_updated"
    DATA_DELETED = "data_deleted"
    SYSTEM_CONFIG_CHANGED = "system_config_changed"
    BACKUP_CREATED = "backup_created"
    BACKUP_RESTORED = "backup_restored"
    MODEL_TRAINED = "model_trained"
    MODEL_DEPLOYED = "model_deployed"
    PREDICTION_MADE = "prediction_made"
    ALERT_TRIGGERED = "alert_triggered"
    SECURITY_VIOLATION = "security_violation"


class AuditLog:
    """
    Audit log for tracking system activity
    """
    
    def __init__(self, db: AsyncSession = None):
        """
        Initialize audit log
        
        Args:
            db: Database session
        """
        self.db = db
        
    async def log_event(
        self,
        event_type: AuditEventType,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        success: bool = True,
    ) -> Dict[str, Any]:
        """
        Log an audit event
        
        Args:
            event_type: Type of event
            user_id: ID of user who performed the action
            resource_type: Type of resource affected
            resource_id: ID of resource affected
            details: Additional details about the event
            ip_address: IP address of user
            success: Whether the action was successful
            
        Returns:
            Audit log entry
        """
        # Create audit log entry
        audit_log_entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "details": details or {},
            "ip_address": ip_address,
            "success": success,
        }
        
        # Log to file
        self._log_to_file(audit_log_entry)
        
        # Log to database if available
        if self.db:
            await self._log_to_database(audit_log_entry)
            
        return audit_log_entry
        
    def _log_to_file(self, audit_log_entry: Dict[str, Any]) -> None:
        """
        Log audit event to file
        
        Args:
            audit_log_entry: Audit log entry
        """
        # Create audit log directory if it doesn't exist
        audit_log_dir = Path(settings.AUDIT_LOG_DIR)
        audit_log_dir.mkdir(parents=True, exist_ok=True)
        
        # Get current date for log file name
        current_date = datetime.utcnow().strftime("%Y-%m-%d")
        audit_log_file = audit_log_dir / f"audit_{current_date}.jsonl"
        
        # Append audit log entry to file
        with open(audit_log_file, "a") as f:
            f.write(json.dumps(audit_log_entry) + "\n")
            
    async def _log_to_database(self, audit_log_entry: Dict[str, Any]) -> None:
        """
        Log audit event to database
        
        Args:
            audit_log_entry: Audit log entry
        """
        # This is a placeholder for the actual implementation
        # In a real implementation, we would insert the audit log entry into the database
        # using SQLAlchemy
        pass
        
    async def search_logs(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        event_types: Optional[List[AuditEventType]] = None,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        success: Optional[bool] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """
        Search audit logs
        
        Args:
            start_time: Start time for search
            end_time: End time for search
            event_types: List of event types to search for
            user_id: User ID to search for
            resource_type: Resource type to search for
            resource_id: Resource ID to search for
            success: Whether the action was successful
            limit: Maximum number of results to return
            offset: Offset for pagination
            
        Returns:
            List of audit log entries
        """
        # This is a placeholder for the actual implementation
        # In a real implementation, we would query the database for audit log entries
        # using SQLAlchemy
        return []


# Create a singleton instance
audit_log = AuditLog()


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware for auditing HTTP requests
    """
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Process HTTP request and log audit event
        
        Args:
            request: HTTP request
            call_next: Next middleware in chain
            
        Returns:
            HTTP response
        """
        # Generate request ID
        request_id = str(uuid.uuid4())
        
        # Add request ID to request state
        request.state.request_id = request_id
        
        # Get start time
        start_time = datetime.utcnow()
        
        # Get client IP address
        client_ip = request.client.host if request.client else None
        
        # Get user ID from request if available
        user_id = None
        if hasattr(request.state, "user") and request.state.user:
            user_id = request.state.user.id
            
        # Process request
        try:
            response = await call_next(request)
            
            # Get end time
            end_time = datetime.utcnow()
            
            # Calculate request duration
            duration_ms = (end_time - start_time).total_seconds() * 1000
            
            # Log successful request
            logger.info(
                f"Request {request_id} completed: {request.method} {request.url.path} "
                f"- {response.status_code} in {duration_ms:.2f}ms"
            )
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            
            # Add audit log entry for sensitive operations
            if _is_sensitive_operation(request):
                await audit_log.log_event(
                    event_type=_get_event_type(request),
                    user_id=user_id,
                    resource_type=_get_resource_type(request),
                    resource_id=_get_resource_id(request),
                    details={
                        "method": request.method,
                        "path": request.url.path,
                        "query_params": str(request.query_params),
                        "duration_ms": duration_ms,
                        "status_code": response.status_code,
                    },
                    ip_address=client_ip,
                    success=response.status_code < 400,
                )
                
            return response
            
        except Exception as e:
            # Get end time
            end_time = datetime.utcnow()
            
            # Calculate request duration
            duration_ms = (end_time - start_time).total_seconds() * 1000
            
            # Log failed request
            logger.error(
                f"Request {request_id} failed: {request.method} {request.url.path} "
                f"- {str(e)} in {duration_ms:.2f}ms"
            )
            
            # Add audit log entry for failed request
            await audit_log.log_event(
                event_type=AuditEventType.SECURITY_VIOLATION,
                user_id=user_id,
                resource_type=_get_resource_type(request),
                resource_id=_get_resource_id(request),
                details={
                    "method": request.method,
                    "path": request.url.path,
                    "query_params": str(request.query_params),
                    "duration_ms": duration_ms,
                    "error": str(e),
                },
                ip_address=client_ip,
                success=False,
            )
            
            # Re-raise exception
            raise


def _is_sensitive_operation(request: Request) -> bool:
    """
    Check if request is a sensitive operation that should be audited
    
    Args:
        request: HTTP request
        
    Returns:
        True if sensitive operation
    """
    # Audit all non-GET requests
    if request.method != "GET":
        return True
        
    # Audit requests to sensitive endpoints
    sensitive_paths = [
        "/api/v1/users",
        "/api/v1/auth",
        "/api/v1/backup",
        "/api/v1/data-retention",
        "/api/v1/ml",
    ]
    
    for path in sensitive_paths:
        if request.url.path.startswith(path):
            return True
            
    return False


def _get_event_type(request: Request) -> AuditEventType:
    """
    Get audit event type for request
    
    Args:
        request: HTTP request
        
    Returns:
        Audit event type
    """
    # Authentication events
    if request.url.path.startswith("/api/v1/auth/login"):
        return AuditEventType.USER_LOGIN
    elif request.url.path.startswith("/api/v1/auth/logout"):
        return AuditEventType.USER_LOGOUT
        
    # User management events
    elif request.url.path.startswith("/api/v1/users"):
        if request.method == "POST":
            return AuditEventType.USER_CREATED
        elif request.method == "PUT" or request.method == "PATCH":
            return AuditEventType.USER_UPDATED
        elif request.method == "DELETE":
            return AuditEventType.USER_DELETED
            
    # API key events
    elif request.url.path.startswith("/api/v1/users/api-key"):
        if request.method == "POST":
            return AuditEventType.API_KEY_CREATED
        elif request.method == "DELETE":
            return AuditEventType.API_KEY_REVOKED
            
    # Backup events
    elif request.url.path.startswith("/api/v1/backup"):
        if "restore" in request.url.path:
            return AuditEventType.BACKUP_RESTORED
        else:
            return AuditEventType.BACKUP_CREATED
            
    # Data events
    elif request.method == "GET":
        return AuditEventType.DATA_ACCESSED
    elif request.method == "POST":
        return AuditEventType.DATA_CREATED
    elif request.method == "PUT" or request.method == "PATCH":
        return AuditEventType.DATA_UPDATED
    elif request.method == "DELETE":
        return AuditEventType.DATA_DELETED
        
    # Default
    return AuditEventType.DATA_ACCESSED


def _get_resource_type(request: Request) -> Optional[str]:
    """
    Get resource type for request
    
    Args:
        request: HTTP request
        
    Returns:
        Resource type
    """
    # Extract resource type from URL path
    path_parts = request.url.path.strip("/").split("/")
    
    if len(path_parts) >= 3:
        return path_parts[2]  # e.g. /api/v1/users -> users
        
    return None


def _get_resource_id(request: Request) -> Optional[str]:
    """
    Get resource ID for request
    
    Args:
        request: HTTP request
        
    Returns:
        Resource ID
    """
    # Extract resource ID from URL path
    path_parts = request.url.path.strip("/").split("/")
    
    if len(path_parts) >= 4:
        return path_parts[3]  # e.g. /api/v1/users/123 -> 123
        
    return None
