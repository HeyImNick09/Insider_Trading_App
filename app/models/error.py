"""
Models for error reporting and tracking
"""
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

from sqlalchemy import Column, String, DateTime, JSON, Integer, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class ErrorReport(Base):
    """
    Model for storing application error reports
    """
    __tablename__ = "error_reports"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    error_type = Column(String, nullable=False, index=True)
    error_message = Column(String, nullable=False)
    stack_trace = Column(Text, nullable=True)
    component = Column(String, nullable=False, index=True)
    severity = Column(String, nullable=False, index=True)  # critical, high, medium, low
    status = Column(String, nullable=False, default="open", index=True)  # open, in_progress, resolved, closed
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String, nullable=True)
    request_path = Column(String, nullable=True)
    request_method = Column(String, nullable=True)
    request_params = Column(JSON, nullable=True)
    request_headers = Column(JSON, nullable=True)
    environment = Column(String, nullable=False, default="production")
    version = Column(String, nullable=True)
    browser = Column(String, nullable=True)
    os = Column(String, nullable=True)
    device = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    resolution_notes = Column(Text, nullable=True)
    is_duplicate = Column(Boolean, nullable=False, default=False)
    duplicate_of = Column(String, ForeignKey("error_reports.id"), nullable=True)
    occurrence_count = Column(Integer, nullable=False, default=1)
    last_occurrence = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="error_reports")
    resolver = relationship("User", foreign_keys=[resolved_by])
    duplicates = relationship("ErrorReport", backref="original", remote_side=[id])
    
    def __repr__(self):
        return f"<ErrorReport(id={self.id}, error_type={self.error_type}, status={self.status})>"


class ErrorComment(Base):
    """
    Model for storing comments on error reports
    """
    __tablename__ = "error_comments"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    error_report_id = Column(String, ForeignKey("error_reports.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    comment = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    error_report = relationship("ErrorReport", backref="comments")
    user = relationship("User")
    
    def __repr__(self):
        return f"<ErrorComment(id={self.id}, error_report_id={self.error_report_id})>"
