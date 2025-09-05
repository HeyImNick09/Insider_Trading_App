"""
Base schemas for the Insider Trading Detection Application
"""
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, EmailStr, Field


class BaseSchema(BaseModel):
    """
    Base schema with common configuration
    """
    class Config:
        from_attributes = True
        populate_by_name = True


class ResponseBase(BaseSchema):
    """
    Base response schema
    """
    success: bool = True
    message: str = "Operation successful"
