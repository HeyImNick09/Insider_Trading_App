"""
Error handling and logging module for the Insider Trading Application.
Provides middleware, custom exceptions, and structured logging.
"""
import os
import sys
import time
import json
import uuid
import logging
import traceback
from datetime import datetime
from typing import Dict, Any, Optional, Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware

# Configure logging
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DIR = os.environ.get("LOG_DIR", "./logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Create logger
logger = logging.getLogger("insider_trading")
logger.setLevel(getattr(logging, LOG_LEVEL))

# Create console handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(logging.Formatter(LOG_FORMAT))
logger.addHandler(console_handler)

# Create file handler
file_handler = logging.FileHandler(os.path.join(LOG_DIR, "app.log"))
file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
logger.addHandler(file_handler)

# Create error file handler
error_file_handler = logging.FileHandler(os.path.join(LOG_DIR, "error.log"))
error_file_handler.setLevel(logging.ERROR)
error_file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
logger.addHandler(error_file_handler)

# Custom exceptions
class InsiderTradingException(Exception):
    """Base exception for Insider Trading Application"""
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)

class DatabaseException(InsiderTradingException):
    """Exception for database errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, details=details)

class AuthenticationException(InsiderTradingException):
    """Exception for authentication errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=401, details=details)

class AuthorizationException(InsiderTradingException):
    """Exception for authorization errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=403, details=details)

class ValidationException(InsiderTradingException):
    """Exception for validation errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=422, details=details)

class ResourceNotFoundException(InsiderTradingException):
    """Exception for resource not found errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=404, details=details)

class RateLimitException(InsiderTradingException):
    """Exception for rate limit errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=429, details=details)

# Middleware
class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Middleware for handling exceptions and logging errors"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Start timer for request duration
        start_time = time.time()
        
        # Log request
        logger.info(f"Request {request_id} started: {request.method} {request.url.path}")
        
        try:
            response = await call_next(request)
            
            # Log response
            process_time = time.time() - start_time
            logger.info(
                f"Request {request_id} completed: {request.method} {request.url.path} "
                f"- Status: {response.status_code} - Duration: {process_time:.3f}s"
            )
            
            return response
        except InsiderTradingException as exc:
            # Handle custom exceptions
            return self._handle_insider_trading_exception(exc, request, start_time, request_id)
        except StarletteHTTPException as exc:
            # Handle HTTP exceptions
            return self._handle_http_exception(exc, request, start_time, request_id)
        except RequestValidationError as exc:
            # Handle validation errors
            return self._handle_validation_error(exc, request, start_time, request_id)
        except Exception as exc:
            # Handle unexpected exceptions
            return self._handle_unexpected_exception(exc, request, start_time, request_id)
    
    def _handle_insider_trading_exception(
        self, exc: InsiderTradingException, request: Request, start_time: float, request_id: str
    ) -> JSONResponse:
        """Handle custom InsiderTradingException"""
        process_time = time.time() - start_time
        
        error_detail = {
            "error": exc.__class__.__name__,
            "message": exc.message,
            "request_id": request_id,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat(),
            **exc.details
        }
        
        logger.error(
            f"Request {request_id} failed: {request.method} {request.url.path} "
            f"- Status: {exc.status_code} - Error: {exc.__class__.__name__} - {exc.message} "
            f"- Duration: {process_time:.3f}s"
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content=error_detail
        )
    
    def _handle_http_exception(
        self, exc: StarletteHTTPException, request: Request, start_time: float, request_id: str
    ) -> JSONResponse:
        """Handle Starlette HTTPException"""
        process_time = time.time() - start_time
        
        error_detail = {
            "error": "HTTPException",
            "message": str(exc.detail),
            "request_id": request_id,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.error(
            f"Request {request_id} failed: {request.method} {request.url.path} "
            f"- Status: {exc.status_code} - Error: HTTPException - {exc.detail} "
            f"- Duration: {process_time:.3f}s"
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content=error_detail
        )
    
    def _handle_validation_error(
        self, exc: RequestValidationError, request: Request, start_time: float, request_id: str
    ) -> JSONResponse:
        """Handle validation errors"""
        process_time = time.time() - start_time
        
        error_detail = {
            "error": "ValidationError",
            "message": "Request validation failed",
            "request_id": request_id,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat(),
            "details": exc.errors()
        }
        
        logger.error(
            f"Request {request_id} failed: {request.method} {request.url.path} "
            f"- Status: 422 - Error: ValidationError - {json.dumps(exc.errors())} "
            f"- Duration: {process_time:.3f}s"
        )
        
        return JSONResponse(
            status_code=422,
            content=error_detail
        )
    
    def _handle_unexpected_exception(
        self, exc: Exception, request: Request, start_time: float, request_id: str
    ) -> JSONResponse:
        """Handle unexpected exceptions"""
        process_time = time.time() - start_time
        
        error_detail = {
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
            "request_id": request_id,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Log full traceback for unexpected exceptions
        logger.error(
            f"Request {request_id} failed with unexpected error: {request.method} {request.url.path} "
            f"- Duration: {process_time:.3f}s\n{traceback.format_exc()}"
        )
        
        return JSONResponse(
            status_code=500,
            content=error_detail
        )

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for detailed request/response logging"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Don't log health check requests to avoid noise
        if request.url.path == "/health" or request.url.path == "/metrics":
            return await call_next(request)
        
        request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
        start_time = time.time()
        
        # Log request details
        request_body = await self._get_request_body(request)
        self._log_request(request, request_body, request_id)
        
        # Process request
        response = await call_next(request)
        
        # Log response details
        response_body = await self._get_response_body(response)
        self._log_response(request, response, response_body, start_time, request_id)
        
        return response
    
    async def _get_request_body(self, request: Request) -> str:
        """Get request body for logging"""
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                request._body = body  # Save body for later use
                return body.decode("utf-8")
            except:
                return "<Unable to decode request body>"
        return ""
    
    async def _get_response_body(self, response: Response) -> str:
        """Get response body for logging"""
        if hasattr(response, "body"):
            try:
                return response.body.decode("utf-8")
            except:
                return "<Unable to decode response body>"
        return ""
    
    def _log_request(self, request: Request, body: str, request_id: str) -> None:
        """Log request details"""
        if LOG_LEVEL == "DEBUG":
            headers = dict(request.headers)
            # Remove sensitive headers
            if "authorization" in headers:
                headers["authorization"] = "Bearer [REDACTED]"
            if "cookie" in headers:
                headers["cookie"] = "[REDACTED]"
            
            # Truncate body if too long
            if len(body) > 1000:
                body = body[:1000] + "... [truncated]"
            
            logger.debug(
                f"Request {request_id} details:\n"
                f"Method: {request.method}\n"
                f"URL: {request.url}\n"
                f"Headers: {json.dumps(headers)}\n"
                f"Body: {body}"
            )
    
    def _log_response(
        self, request: Request, response: Response, body: str, start_time: float, request_id: str
    ) -> None:
        """Log response details"""
        if LOG_LEVEL == "DEBUG":
            process_time = time.time() - start_time
            
            # Truncate body if too long
            if len(body) > 1000:
                body = body[:1000] + "... [truncated]"
            
            logger.debug(
                f"Response {request_id} details:\n"
                f"Status: {response.status_code}\n"
                f"Duration: {process_time:.3f}s\n"
                f"Headers: {json.dumps(dict(response.headers))}\n"
                f"Body: {body}"
            )

class CircuitBreakerMiddleware(BaseHTTPMiddleware):
    """Circuit breaker middleware to prevent cascading failures"""
    
    def __init__(self, app: FastAPI, error_threshold: int = 5, reset_timeout: int = 30):
        super().__init__(app)
        self.error_threshold = error_threshold
        self.reset_timeout = reset_timeout
        self.error_count = 0
        self.last_error_time = 0
        self.circuit_open = False
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Always allow health check endpoints
        if request.url.path == "/health" or request.url.path == "/metrics":
            return await call_next(request)
        
        # Check if circuit is open
        if self.circuit_open:
            current_time = time.time()
            if current_time - self.last_error_time > self.reset_timeout:
                # Reset circuit after timeout
                logger.info("Circuit breaker reset after timeout")
                self.circuit_open = False
                self.error_count = 0
            else:
                # Circuit is open, return error
                logger.warning(f"Circuit breaker open, rejecting request to {request.url.path}")
                return JSONResponse(
                    status_code=503,
                    content={
                        "error": "ServiceUnavailable",
                        "message": "Service temporarily unavailable, please try again later",
                        "retry_after": int(self.reset_timeout - (time.time() - self.last_error_time))
                    }
                )
        
        try:
            # Process request normally
            response = await call_next(request)
            
            # Reset error count on successful responses
            if response.status_code < 500:
                self.error_count = 0
            
            return response
        except Exception as exc:
            # Increment error count
            self.error_count += 1
            self.last_error_time = time.time()
            
            # Open circuit if error threshold reached
            if self.error_count >= self.error_threshold:
                self.circuit_open = True
                logger.error(f"Circuit breaker opened after {self.error_count} consecutive errors")
            
            # Re-raise exception for other middleware to handle
            raise exc

# Setup function
def setup_error_handling(app: FastAPI) -> None:
    """Set up error handling and logging for the application"""
    # Create logs directory
    os.makedirs(LOG_DIR, exist_ok=True)
    
    # Add middleware
    app.add_middleware(ErrorHandlingMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(CircuitBreakerMiddleware)
    
    # Add exception handlers
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "HTTPException",
                "message": str(exc.detail),
                "path": request.url.path,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": "ValidationError",
                "message": "Request validation failed",
                "path": request.url.path,
                "timestamp": datetime.utcnow().isoformat(),
                "details": exc.errors()
            }
        )
    
    @app.exception_handler(InsiderTradingException)
    async def insider_trading_exception_handler(request: Request, exc: InsiderTradingException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.__class__.__name__,
                "message": exc.message,
                "path": request.url.path,
                "timestamp": datetime.utcnow().isoformat(),
                **exc.details
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        # Log the full exception
        logger.error(f"Unhandled exception: {str(exc)}\n{traceback.format_exc()}")
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "path": request.url.path,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    logger.info("Error handling and logging setup complete")
