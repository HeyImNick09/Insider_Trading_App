"""
Schemas for machine learning models
"""
from enum import Enum
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from pydantic import BaseModel, Field


class TimeFrame(str, Enum):
    """Timeframe for predictions"""
    SHORT = "short"  # 1-5 days
    MEDIUM = "medium"  # 5-30 days
    LONG = "long"  # 30+ days


class ModelType(str, Enum):
    """Type of machine learning model"""
    REGRESSION = "regression"
    CLASSIFICATION = "classification"
    RANKING = "ranking"


class PredictionTarget(str, Enum):
    """Target variable for predictions"""
    PRICE_CHANGE = "price_change"
    PRICE_DIRECTION = "price_direction"
    VOLATILITY = "volatility"
    VOLUME = "volume"
    RELATIVE_STRENGTH = "relative_strength"


class FeatureImportance(BaseModel):
    """Feature importance for a model"""
    feature: str
    importance: float


class FeatureSet(BaseModel):
    """Set of features for a model"""
    features: List[str]
    target: str
    description: Optional[str] = None


class ModelMetrics(BaseModel):
    """Metrics for a trained model"""
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    roc_auc: Optional[float] = None
    mse: Optional[float] = None
    rmse: Optional[float] = None
    mae: Optional[float] = None
    r2: Optional[float] = None
    custom_metrics: Optional[Dict[str, float]] = None


class ModelInfo(BaseModel):
    """Information about a trained model"""
    id: str
    name: str
    description: Optional[str] = None
    model_type: ModelType
    prediction_target: PredictionTarget
    timeframe: TimeFrame
    features: List[str]
    feature_importances: Optional[List[FeatureImportance]] = None
    metrics: Optional[ModelMetrics] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    version: str
    is_active: bool = True


class PredictionRequest(BaseModel):
    """Request for a prediction"""
    trade_id: Optional[int] = None
    company_id: Optional[int] = None
    ticker: Optional[str] = None
    model_id: Optional[str] = None
    timeframe: TimeFrame = TimeFrame.MEDIUM
    features: Optional[Dict[str, Any]] = None


class PredictionResult(BaseModel):
    """Result of a prediction"""
    prediction_id: str
    model_id: str
    model_name: str
    model_version: str
    trade_id: Optional[int] = None
    company_id: Optional[int] = None
    ticker: Optional[str] = None
    prediction_target: PredictionTarget
    timeframe: TimeFrame
    prediction_value: float
    prediction_probability: Optional[float] = None
    prediction_interval: Optional[Dict[str, float]] = None
    feature_contributions: Optional[Dict[str, float]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TrainingRequest(BaseModel):
    """Request to train a model"""
    name: str
    description: Optional[str] = None
    model_type: ModelType
    prediction_target: PredictionTarget
    timeframe: TimeFrame
    start_date: datetime
    end_date: datetime
    min_trade_value: Optional[float] = 10000.0
    max_trades: Optional[int] = 5000
    test_size: Optional[float] = 0.2
    hyperparameters: Optional[Dict[str, Any]] = None


class TrainingResult(BaseModel):
    """Result of training a model"""
    model_info: ModelInfo
    training_time: float  # in seconds
    samples_count: int
    feature_count: int
    test_metrics: ModelMetrics
    validation_metrics: Optional[ModelMetrics] = None
    hyperparameters: Dict[str, Any]
    is_deployed: bool = False
