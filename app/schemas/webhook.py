"""
Pydantic schemas for webhook events
"""
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.broker import BrokerType


class WebhookEventBase(BaseModel):
    """
    Base schema for webhook events
    """
    broker_type: BrokerType
    event_type: str
    payload: Dict[str, Any]


class WebhookEventCreate(WebhookEventBase):
    """
    Schema for creating webhook events
    """
    pass


class WebhookEventUpdate(BaseModel):
    """
    Schema for updating webhook events
    """
    processed: Optional[bool] = None
    processing_error: Optional[str] = None
    processed_at: Optional[datetime] = None


class WebhookEvent(WebhookEventBase):
    """
    Schema for webhook events
    """
    id: UUID
    processed: bool
    processing_error: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class WebhookEventResponse(BaseModel):
    """
    Response schema for webhook endpoints
    """
    id: UUID
    status: str
    message: str
