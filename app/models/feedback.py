"""
Models for user feedback system
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, DateTime, Text, Integer, Boolean, ForeignKey, Enum
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class FeedbackType(str, Enum):
    """
    Types of user feedback
    """
    BUG_REPORT = "bug_report"
    FEATURE_REQUEST = "feature_request"
    GENERAL_FEEDBACK = "general_feedback"
    USABILITY_ISSUE = "usability_issue"
    PERFORMANCE_ISSUE = "performance_issue"
    CONTENT_ISSUE = "content_issue"
    OTHER = "other"


class FeedbackStatus(str, Enum):
    """
    Status of user feedback
    """
    NEW = "new"
    UNDER_REVIEW = "under_review"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"
    DUPLICATE = "duplicate"


class UserFeedback(Base):
    """
    Model for storing user feedback
    """
    __tablename__ = "user_feedback"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    feedback_type = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String, nullable=False, default=FeedbackStatus.NEW, index=True)
    priority = Column(String, nullable=False, default="medium", index=True)  # low, medium, high, critical
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    is_public = Column(Boolean, nullable=False, default=False)
    upvotes = Column(Integer, nullable=False, default=0)
    duplicate_of = Column(String, ForeignKey("user_feedback.id"), nullable=True)
    browser = Column(String, nullable=True)
    os = Column(String, nullable=True)
    device = Column(String, nullable=True)
    app_version = Column(String, nullable=True)
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="feedback")
    assignee = relationship("User", foreign_keys=[assigned_to])
    duplicates = relationship("UserFeedback", backref="original", remote_side=[id])
    comments = relationship("FeedbackComment", back_populates="feedback", cascade="all, delete-orphan")
    attachments = relationship("FeedbackAttachment", back_populates="feedback", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<UserFeedback(id={self.id}, type={self.feedback_type}, status={self.status})>"


class FeedbackComment(Base):
    """
    Model for storing comments on user feedback
    """
    __tablename__ = "feedback_comments"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    feedback_id = Column(String, ForeignKey("user_feedback.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    comment = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_internal = Column(Boolean, nullable=False, default=False)  # Internal comments not visible to users
    
    # Relationships
    feedback = relationship("UserFeedback", back_populates="comments")
    user = relationship("User")
    
    def __repr__(self):
        return f"<FeedbackComment(id={self.id}, feedback_id={self.feedback_id})>"


class FeedbackAttachment(Base):
    """
    Model for storing attachments to user feedback
    """
    __tablename__ = "feedback_attachments"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    feedback_id = Column(String, ForeignKey("user_feedback.id"), nullable=False)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    uploaded_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    feedback = relationship("UserFeedback", back_populates="attachments")
    user = relationship("User")
    
    def __repr__(self):
        return f"<FeedbackAttachment(id={self.id}, feedback_id={self.feedback_id}, file_name={self.file_name})>"


class FeedbackUpvote(Base):
    """
    Model for tracking user upvotes on feedback
    """
    __tablename__ = "feedback_upvotes"
    
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    feedback_id = Column(String, ForeignKey("user_feedback.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    feedback = relationship("UserFeedback")
    user = relationship("User")
    
    def __repr__(self):
        return f"<FeedbackUpvote(feedback_id={self.feedback_id}, user_id={self.user_id})>"
