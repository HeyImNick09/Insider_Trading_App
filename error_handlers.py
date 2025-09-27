"""
Error handling module for Insider Trading Application

This module provides standardized error responses and exception handling.
"""
from typing import Dict, Any, Optional, List, Union
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel

# Error response models
class ErrorDetail(BaseModel):
    """Error detail model"""
    loc: Optional[List[str]] = None
    msg: str
    type: str
    code: Optional[str] = None

class ErrorResponse(BaseModel):
    """Error response model"""
    status_code: int
    message: str
    details: Optional[List[ErrorDetail]] = None
    request_id: Optional[str] = None

# Error codes
class ErrorCodes:
    """Error codes"""
    AUTHENTICATION_ERROR = "auth_error"
    AUTHORIZATION_ERROR = "auth_forbidden"
    VALIDATION_ERROR = "validation_error"
    DATABASE_ERROR = "db_error"
    BROKER_ERROR = "broker_error"
    TRADING_ERROR = "trading_error"
    MARKET_DATA_ERROR = "market_data_error"
    SYSTEM_ERROR = "system_error"
    NOT_FOUND = "not_found"

# Exception handlers
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handle validation exceptions
    
    Args:
        request: Request
        exc: Validation exception
        
    Returns:
        JSON response with error details
    """
    details = []
    for error in exc.errors():
        detail = ErrorDetail(
            loc=error.get("loc"),
            msg=error.get("msg"),
            type=error.get("type"),
            code=ErrorCodes.VALIDATION_ERROR
        )
        details.append(detail)
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Validation error",
            details=details,
            request_id=str(request.state.request_id) if hasattr(request.state, "request_id") else None
        ).dict()
    )

# Helper functions
def create_error_response(
    status_code: int,
    message: str,
    details: Optional[List[Dict[str, Any]]] = None,
    error_code: Optional[str] = None,
    request_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create standardized error response
    
    Args:
        status_code: HTTP status code
        message: Error message
        details: Error details
        error_code: Error code
        request_id: Request ID
        
    Returns:
        Error response dictionary
    """
    error_details = []
    if details:
        for detail in details:
            error_detail = ErrorDetail(
                loc=detail.get("loc"),
                msg=detail.get("msg"),
                type=detail.get("type"),
                code=detail.get("code", error_code)
            )
            error_details.append(error_detail)
    
    return ErrorResponse(
        status_code=status_code,
        message=message,
        details=error_details if error_details else None,
        request_id=request_id
    ).dict()

def broker_error_response(message: str, details: Optional[str] = None) -> Dict[str, Any]:
    """
    Create broker error response
    
    Args:
        message: Error message
        details: Error details
        
    Returns:
        Error response dictionary
    """
    error_details = []
    if details:
        error_details.append(
            ErrorDetail(
                msg=details,
                type="broker_error",
                code=ErrorCodes.BROKER_ERROR
            )
        )
    
    return ErrorResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message=message,
        details=error_details if error_details else None
    ).dict()

def trading_error_response(message: str, details: Optional[str] = None) -> Dict[str, Any]:
    """
    Create trading error response
    
    Args:
        message: Error message
        details: Error details
        
    Returns:
        Error response dictionary
    """
    error_details = []
    if details:
        error_details.append(
            ErrorDetail(
                msg=details,
                type="trading_error",
                code=ErrorCodes.TRADING_ERROR
            )
        )
    
    return ErrorResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message=message,
        details=error_details if error_details else None
    ).dict()

def database_error_response(message: str, details: Optional[str] = None) -> Dict[str, Any]:
    """
    Create database error response
    
    Args:
        message: Error message
        details: Error details
        
    Returns:
        Error response dictionary
    """
    error_details = []
    if details:
        error_details.append(
            ErrorDetail(
                msg=details,
                type="database_error",
                code=ErrorCodes.DATABASE_ERROR
            )
        )
    
    return ErrorResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message=message,
        details=error_details if error_details else None
    ).dict()
