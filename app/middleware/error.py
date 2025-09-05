"""
Middleware for error handling and reporting
"""
import logging
from typing import Callable, Optional

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.core.error_handler import error_handler
from app.middleware.auth import get_current_user_optional

logger = logging.getLogger(__name__)


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for handling and reporting errors
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and handle any errors
        
        Args:
            request: FastAPI request
            call_next: Next middleware or endpoint handler
            
        Returns:
            Response
        """
        try:
            # Process the request
            return await call_next(request)
        except Exception as exc:
            # Get user ID if available
            user_id = None
            try:
                user = await get_current_user_optional(request)
                if user:
                    user_id = user.id
            except Exception:
                # Ignore errors when getting user
                pass
                
            # Report the error
            await error_handler.handle_request_exception(
                request=request,
                error=exc,
                user_id=user_id,
            )
            
            # Log the error
            logger.exception(f"Unhandled exception in request: {str(exc)}")
            
            # Return error response
            return JSONResponse(
                status_code=500,
                content={
                    "detail": "An internal server error occurred. The error has been logged and will be investigated."
                },
            )
