"""
Schemas for predictive analytics
"""
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field


class PredictionResult(BaseModel):
    """Schema for prediction result"""
    direction: str = Field(..., description="Predicted price movement direction ('up' or 'down')")
    up_probability: float = Field(..., description="Probability of upward price movement")
    down_probability: float = Field(..., description="Probability of downward price movement")
    predicted_change_pct: float = Field(..., description="Predicted percentage change in price")
    confidence: float = Field(..., description="Confidence level of the prediction")


class TradePrediction(BaseModel):
    """Schema for trade prediction"""
    trade_id: int = Field(..., description="ID of the insider trade")
    company_name: str = Field(..., description="Name of the company")
    company_ticker: str = Field(..., description="Stock ticker of the company")
    transaction_date: str = Field(..., description="Date of the insider transaction")
    transaction_type: str = Field(..., description="Type of transaction (Purchase or Sale)")
    total_value: float = Field(..., description="Total value of the transaction")
    prediction: PredictionResult = Field(..., description="Prediction results")
    prediction_date: str = Field(..., description="Date when the prediction was made")


class SectorPredictionSummary(BaseModel):
    """Schema for sector prediction summary"""
    up_count: int = Field(..., description="Number of predicted upward movements")
    down_count: int = Field(..., description="Number of predicted downward movements")
    total_trades: int = Field(..., description="Total number of trades analyzed")
    avg_confidence: float = Field(..., description="Average confidence of predictions")
    avg_predicted_change: float = Field(..., description="Average predicted percentage change")
    sentiment: str = Field(..., description="Overall sentiment (bullish or bearish)")
    strength: float = Field(..., description="Strength of the sentiment (0-1)")


class SectorPredictions(BaseModel):
    """Schema for sector predictions"""
    __root__: Dict[str, SectorPredictionSummary] = Field(
        ..., description="Prediction summaries by sector"
    )


class TrainModelResponse(BaseModel):
    """Schema for train model response"""
    success: bool = Field(..., description="Whether training was successful")
    message: str = Field(..., description="Status message")
    last_training_date: Optional[str] = Field(None, description="Date of last successful training")


class PredictionRequest(BaseModel):
    """Schema for prediction request"""
    trade_id: int = Field(..., description="ID of the insider trade to predict for")


class TopPredictionsRequest(BaseModel):
    """Schema for top predictions request"""
    limit: int = Field(10, description="Maximum number of predictions to return")
    min_confidence: float = Field(0.7, description="Minimum confidence threshold")
    direction: Optional[str] = Field(None, description="Optional filter for direction ('up' or 'down')")
