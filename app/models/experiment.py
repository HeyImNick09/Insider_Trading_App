"""
Models for A/B testing experiments
"""
import enum
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Enum, Text, JSON
from sqlalchemy.orm import relationship

from app.db.base_class import Base
from app.utils.uuid import generate_uuid


class ExperimentStatus(str, enum.Enum):
    """Experiment status enum"""
    DRAFT = "draft"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class ExperimentType(str, enum.Enum):
    """Experiment type enum"""
    AB_TEST = "ab_test"
    FEATURE_FLAG = "feature_flag"
    MULTIVARIATE = "multivariate"


class Experiment(Base):
    """
    Experiment model for A/B testing
    """
    __tablename__ = "experiments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    key = Column(String(100), nullable=False, unique=True, index=True)
    type = Column(Enum(ExperimentType), nullable=False, default=ExperimentType.AB_TEST)
    status = Column(Enum(ExperimentStatus), nullable=False, default=ExperimentStatus.DRAFT)
    
    # Experiment configuration
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    sample_size = Column(Float, nullable=True)  # Percentage of users to include (0-100)
    
    # Targeting
    user_targeting = Column(JSON, nullable=True)  # JSON with targeting rules
    
    # Metadata
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    variants = relationship("ExperimentVariant", back_populates="experiment", cascade="all, delete-orphan")
    metrics = relationship("ExperimentMetric", back_populates="experiment", cascade="all, delete-orphan")
    exposures = relationship("ExperimentExposure", back_populates="experiment", cascade="all, delete-orphan")
    events = relationship("ExperimentEvent", back_populates="experiment", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Experiment {self.name}>"


class ExperimentVariant(Base):
    """
    Experiment variant model
    """
    __tablename__ = "experiment_variants"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    experiment_id = Column(String(36), ForeignKey("experiments.id"), nullable=False)
    name = Column(String(255), nullable=False)
    key = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Configuration
    is_control = Column(Boolean, default=False, nullable=False)
    traffic_allocation = Column(Float, nullable=False, default=50.0)  # Percentage (0-100)
    configuration = Column(JSON, nullable=True)  # Variant-specific configuration
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="variants")
    exposures = relationship("ExperimentExposure", back_populates="variant", cascade="all, delete-orphan")
    events = relationship("ExperimentEvent", back_populates="variant", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ExperimentVariant {self.name}>"


class ExperimentMetric(Base):
    """
    Experiment metric model
    """
    __tablename__ = "experiment_metrics"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    experiment_id = Column(String(36), ForeignKey("experiments.id"), nullable=False)
    name = Column(String(255), nullable=False)
    key = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Metric configuration
    event_name = Column(String(255), nullable=True)  # Event to track
    is_primary = Column(Boolean, default=False, nullable=False)
    goal_type = Column(String(50), nullable=True)  # increase, decrease
    goal_value = Column(Float, nullable=True)  # Target value
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="metrics")
    
    def __repr__(self):
        return f"<ExperimentMetric {self.name}>"


class ExperimentExposure(Base):
    """
    Experiment exposure model - tracks when a user is exposed to an experiment variant
    """
    __tablename__ = "experiment_exposures"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    experiment_id = Column(String(36), ForeignKey("experiments.id"), nullable=False)
    variant_id = Column(String(36), ForeignKey("experiment_variants.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(100), nullable=True)
    
    # Context
    context = Column(JSON, nullable=True)  # Additional context about the exposure
    
    # Timestamps
    first_exposure = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_exposure = Column(DateTime, default=datetime.utcnow, nullable=False)
    exposure_count = Column(Integer, default=1, nullable=False)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="exposures")
    variant = relationship("ExperimentVariant", back_populates="exposures")
    
    def __repr__(self):
        return f"<ExperimentExposure {self.id}>"


class ExperimentEvent(Base):
    """
    Experiment event model - tracks events related to experiments
    """
    __tablename__ = "experiment_events"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    experiment_id = Column(String(36), ForeignKey("experiments.id"), nullable=False)
    variant_id = Column(String(36), ForeignKey("experiment_variants.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(100), nullable=True)
    
    # Event details
    event_name = Column(String(255), nullable=False)
    event_value = Column(Float, nullable=True)
    event_data = Column(JSON, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="events")
    variant = relationship("ExperimentVariant", back_populates="events")
    
    def __repr__(self):
        return f"<ExperimentEvent {self.event_name}>"
