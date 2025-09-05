"""
Pydantic schemas for A/B testing experiments
"""
from datetime import datetime
from typing import List, Optional, Dict, Any, Union

from pydantic import BaseModel, Field, validator, root_validator

from app.models.experiment import ExperimentStatus, ExperimentType


# Base schemas
class ExperimentVariantBase(BaseModel):
    """Base schema for experiment variant"""
    name: str
    key: str
    description: Optional[str] = None
    is_control: bool = False
    traffic_allocation: float = Field(50.0, ge=0.0, le=100.0)
    configuration: Optional[Dict[str, Any]] = None


class ExperimentMetricBase(BaseModel):
    """Base schema for experiment metric"""
    name: str
    key: str
    description: Optional[str] = None
    event_name: Optional[str] = None
    is_primary: bool = False
    goal_type: Optional[str] = None
    goal_value: Optional[float] = None


class ExperimentBase(BaseModel):
    """Base schema for experiment"""
    name: str
    description: Optional[str] = None
    key: str
    type: ExperimentType = ExperimentType.AB_TEST
    status: ExperimentStatus = ExperimentStatus.DRAFT
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    sample_size: Optional[float] = Field(None, ge=0.0, le=100.0)
    user_targeting: Optional[Dict[str, Any]] = None


# Create schemas
class ExperimentVariantCreate(ExperimentVariantBase):
    """Schema for creating an experiment variant"""
    pass


class ExperimentMetricCreate(ExperimentMetricBase):
    """Schema for creating an experiment metric"""
    pass


class ExperimentCreate(ExperimentBase):
    """Schema for creating an experiment"""
    variants: List[ExperimentVariantCreate]
    metrics: Optional[List[ExperimentMetricCreate]] = None

    @validator('variants')
    def validate_variants(cls, v):
        """Validate that there is at least one variant"""
        if not v or len(v) < 1:
            raise ValueError("At least one variant is required")
        
        # Check for control variant
        has_control = any(variant.is_control for variant in v)
        if not has_control:
            raise ValueError("At least one variant must be marked as control")
        
        # Check for duplicate keys
        keys = [variant.key for variant in v]
        if len(keys) != len(set(keys)):
            raise ValueError("Variant keys must be unique")
        
        # Check that traffic allocations sum to 100%
        total_allocation = sum(variant.traffic_allocation for variant in v)
        if abs(total_allocation - 100.0) > 0.01:  # Allow small floating point errors
            raise ValueError(f"Traffic allocations must sum to 100% (got {total_allocation}%)")
        
        return v


# Update schemas
class ExperimentVariantUpdate(BaseModel):
    """Schema for updating an experiment variant"""
    name: Optional[str] = None
    description: Optional[str] = None
    is_control: Optional[bool] = None
    traffic_allocation: Optional[float] = Field(None, ge=0.0, le=100.0)
    configuration: Optional[Dict[str, Any]] = None


class ExperimentMetricUpdate(BaseModel):
    """Schema for updating an experiment metric"""
    name: Optional[str] = None
    description: Optional[str] = None
    event_name: Optional[str] = None
    is_primary: Optional[bool] = None
    goal_type: Optional[str] = None
    goal_value: Optional[float] = None


class ExperimentUpdate(BaseModel):
    """Schema for updating an experiment"""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ExperimentStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    sample_size: Optional[float] = Field(None, ge=0.0, le=100.0)
    user_targeting: Optional[Dict[str, Any]] = None


# DB schemas
class ExperimentVariant(ExperimentVariantBase):
    """Schema for experiment variant from DB"""
    id: str
    experiment_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ExperimentMetric(ExperimentMetricBase):
    """Schema for experiment metric from DB"""
    id: str
    experiment_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class Experiment(ExperimentBase):
    """Schema for experiment from DB"""
    id: str
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    variants: List[ExperimentVariant] = []
    metrics: List[ExperimentMetric] = []

    class Config:
        orm_mode = True


# Filter schemas
class ExperimentFilter(BaseModel):
    """Schema for filtering experiments"""
    status: Optional[List[ExperimentStatus]] = None
    type: Optional[List[ExperimentType]] = None
    search_term: Optional[str] = None
    created_by: Optional[int] = None
    start_date_from: Optional[datetime] = None
    start_date_to: Optional[datetime] = None
    end_date_from: Optional[datetime] = None
    end_date_to: Optional[datetime] = None


# Exposure and event schemas
class ExperimentExposureCreate(BaseModel):
    """Schema for creating an experiment exposure"""
    experiment_id: str
    variant_id: str
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ExperimentEventCreate(BaseModel):
    """Schema for creating an experiment event"""
    experiment_id: str
    variant_id: Optional[str] = None
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    event_name: str
    event_value: Optional[float] = None
    event_data: Optional[Dict[str, Any]] = None


class ExperimentExposure(BaseModel):
    """Schema for experiment exposure from DB"""
    id: str
    experiment_id: str
    variant_id: str
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    first_exposure: datetime
    last_exposure: datetime
    exposure_count: int

    class Config:
        orm_mode = True


class ExperimentEvent(BaseModel):
    """Schema for experiment event from DB"""
    id: str
    experiment_id: str
    variant_id: Optional[str] = None
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    event_name: str
    event_value: Optional[float] = None
    event_data: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        orm_mode = True


# Results schemas
class VariantResult(BaseModel):
    """Schema for variant result"""
    variant_id: str
    variant_key: str
    variant_name: str
    is_control: bool
    users: int
    sessions: int
    exposures: int
    conversion_rate: Optional[float] = None
    improvement: Optional[float] = None
    p_value: Optional[float] = None
    is_significant: Optional[bool] = None
    metrics: Dict[str, Any] = {}


class ExperimentResult(BaseModel):
    """Schema for experiment result"""
    experiment_id: str
    experiment_name: str
    status: ExperimentStatus
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    total_users: int
    total_sessions: int
    total_exposures: int
    variants: List[VariantResult]
    winning_variant_id: Optional[str] = None
    has_significant_result: bool = False


# Assignment schema
class ExperimentAssignment(BaseModel):
    """Schema for experiment assignment"""
    experiment_id: str
    experiment_key: str
    variant_id: str
    variant_key: str
    is_control: bool
    configuration: Optional[Dict[str, Any]] = None
