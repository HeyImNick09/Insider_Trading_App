"""
Schemas for error reporting and tracking
"""
from datetime import datetime
from typing import Dict, Any, Optional, List

from pydantic import BaseModel, Field


class ErrorCommentBase(BaseModel):
    """
    Base schema for error comments
    """
    comment: str


class ErrorCommentCreate(ErrorCommentBase):
    """
    Schema for creating error comments
    """
    pass


class ErrorComment(ErrorCommentBase):
    """
    Schema for error comments
    """
    id: str
    error_report_id: str
    user_id: int
    timestamp: datetime
    
    class Config:
        orm_mode = True


class ErrorReportBase(BaseModel):
    """
    Base schema for error reports
    """
    error_type: str
    error_message: str
    stack_trace: Optional[str] = None
    component: str
    severity: str
    request_path: Optional[str] = None
    request_method: Optional[str] = None
    request_params: Optional[Dict[str, Any]] = None
    request_headers: Optional[Dict[str, Any]] = None
    environment: str = "production"
    version: Optional[str] = None
    browser: Optional[str] = None
    os: Optional[str] = None
    device: Optional[str] = None
    ip_address: Optional[str] = None


class ErrorReportCreate(ErrorReportBase):
    """
    Schema for creating error reports
    """
    session_id: Optional[str] = None
    user_id: Optional[int] = None


class ErrorReportUpdate(BaseModel):
    """
    Schema for updating error reports
    """
    status: Optional[str] = None
    severity: Optional[str] = None
    resolution_notes: Optional[str] = None
    is_duplicate: Optional[bool] = None
    duplicate_of: Optional[str] = None


class ErrorReport(ErrorReportBase):
    """
    Schema for error reports
    """
    id: str
    timestamp: datetime
    status: str
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[int] = None
    resolution_notes: Optional[str] = None
    is_duplicate: bool
    duplicate_of: Optional[str] = None
    occurrence_count: int
    last_occurrence: datetime
    comments: List[ErrorComment] = []
    
    class Config:
        orm_mode = True


class ErrorReportFilter(BaseModel):
    """
    Schema for filtering error reports
    """
    error_type: Optional[str] = None
    component: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    environment: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    user_id: Optional[int] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class ErrorReportSummary(BaseModel):
    """
    Schema for error report summary
    """
    total_errors: int
    open_errors: int
    critical_errors: int
    high_severity_errors: int
    most_common_error_type: str
    most_affected_component: str
    recent_errors: List[ErrorReport]
