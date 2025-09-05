"""
Schemas for user feedback system
"""
from datetime import datetime
from typing import List, Optional, Dict, Any

from pydantic import BaseModel, Field, validator


class FeedbackCommentBase(BaseModel):
    """
    Base schema for feedback comments
    """
    comment: str
    is_internal: bool = False


class FeedbackCommentCreate(FeedbackCommentBase):
    """
    Schema for creating feedback comments
    """
    pass


class FeedbackComment(FeedbackCommentBase):
    """
    Schema for feedback comments
    """
    id: str
    feedback_id: str
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True


class FeedbackAttachmentBase(BaseModel):
    """
    Base schema for feedback attachments
    """
    file_name: str
    file_type: str
    file_size: int


class FeedbackAttachmentCreate(FeedbackAttachmentBase):
    """
    Schema for creating feedback attachments
    """
    file_path: str


class FeedbackAttachment(FeedbackAttachmentBase):
    """
    Schema for feedback attachments
    """
    id: str
    feedback_id: str
    uploaded_at: datetime
    uploaded_by: int
    file_path: str
    
    class Config:
        orm_mode = True


class UserFeedbackBase(BaseModel):
    """
    Base schema for user feedback
    """
    feedback_type: str
    title: str
    description: str
    priority: str = "medium"
    is_public: bool = False
    browser: Optional[str] = None
    os: Optional[str] = None
    device: Optional[str] = None
    app_version: Optional[str] = None


class UserFeedbackCreate(UserFeedbackBase):
    """
    Schema for creating user feedback
    """
    pass


class UserFeedbackUpdate(BaseModel):
    """
    Schema for updating user feedback
    """
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[int] = None
    resolution_notes: Optional[str] = None
    is_public: Optional[bool] = None
    duplicate_of: Optional[str] = None


class UserFeedback(UserFeedbackBase):
    """
    Schema for user feedback
    """
    id: str
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    status: str
    assigned_to: Optional[int] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    upvotes: int
    duplicate_of: Optional[str] = None
    comments: List[FeedbackComment] = []
    attachments: List[FeedbackAttachment] = []
    
    class Config:
        orm_mode = True


class UserFeedbackFilter(BaseModel):
    """
    Schema for filtering user feedback
    """
    feedback_type: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    user_id: Optional[int] = None
    assigned_to: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    search_term: Optional[str] = None
    is_public: Optional[bool] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class FeedbackUpvoteCreate(BaseModel):
    """
    Schema for creating feedback upvotes
    """
    feedback_id: str


class FeedbackUpvote(BaseModel):
    """
    Schema for feedback upvotes
    """
    id: str
    feedback_id: str
    user_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True


class FeedbackSummary(BaseModel):
    """
    Schema for feedback summary
    """
    total_feedback: int
    open_feedback: int
    bug_reports: int
    feature_requests: int
    high_priority: int
    recent_feedback: List[UserFeedback]
