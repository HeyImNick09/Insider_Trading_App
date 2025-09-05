"""
Pydantic schemas for risk management
"""
from typing import Dict, List, Optional, Any, Union
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, validator

from app.schemas.predictions import PredictionResponse


class MarketCondition(str, Enum):
    """Market condition enum"""
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"


class PositionSizeRequest(BaseModel):
    """Request schema for position size calculation"""
    account_id: int = Field(..., description="Trading account ID")
    ticker: str = Field(..., description="Stock ticker")
    prediction_confidence: float = Field(
        ..., 
        description="Confidence level of the prediction (0-1)",
        ge=0.0,
        le=1.0
    )
    prediction_change_pct: float = Field(
        ..., 
        description="Predicted percentage change"
    )
    max_position_size: Optional[float] = Field(
        None, 
        description="Maximum position size as percentage of portfolio (0-1)",
        ge=0.0,
        le=1.0
    )
    
    class Config:
        schema_extra = {
            "example": {
                "account_id": 1,
                "ticker": "AAPL",
                "prediction_confidence": 0.85,
                "prediction_change_pct": 2.5,
                "max_position_size": 0.05
            }
        }


class PositionSizeResponse(BaseModel):
    """Response schema for position size calculation"""
    success: bool = Field(..., description="Whether the calculation was successful")
    account_id: Optional[int] = Field(None, description="Trading account ID")
    ticker: Optional[str] = Field(None, description="Stock ticker")
    position_size_pct: Optional[float] = Field(None, description="Position size as percentage of portfolio")
    max_shares: Optional[int] = Field(None, description="Maximum number of shares to trade")
    max_value: Optional[float] = Field(None, description="Maximum dollar value of the trade")
    current_price: Optional[float] = Field(None, description="Current price of the stock")
    confidence: Optional[float] = Field(None, description="Confidence level of the prediction")
    sector: Optional[str] = Field(None, description="Company sector")
    sector_exposure: Optional[float] = Field(None, description="Current sector exposure as percentage of portfolio")
    volatility: Optional[float] = Field(None, description="Stock volatility")
    error: Optional[str] = Field(None, description="Error message if calculation failed")


class StopLossRequest(BaseModel):
    """Request schema for stop loss calculation"""
    entry_price: float = Field(..., description="Entry price for the position", gt=0)
    prediction_confidence: float = Field(
        ..., 
        description="Confidence level of the prediction (0-1)",
        ge=0.0,
        le=1.0
    )
    custom_stop_loss_pct: Optional[float] = Field(
        None, 
        description="Custom stop loss percentage",
        ge=0.0,
        le=0.5
    )
    
    class Config:
        schema_extra = {
            "example": {
                "entry_price": 150.75,
                "prediction_confidence": 0.85,
                "custom_stop_loss_pct": 0.03
            }
        }


class StopLossResponse(BaseModel):
    """Response schema for stop loss calculation"""
    entry_price: float = Field(..., description="Entry price for the position")
    stop_loss_price: float = Field(..., description="Calculated stop loss price")
    stop_loss_pct: float = Field(..., description="Stop loss as percentage of entry price")
    confidence: float = Field(..., description="Confidence level used in calculation")


class TakeProfitRequest(BaseModel):
    """Request schema for take profit calculation"""
    entry_price: float = Field(..., description="Entry price for the position", gt=0)
    prediction_confidence: float = Field(
        ..., 
        description="Confidence level of the prediction (0-1)",
        ge=0.0,
        le=1.0
    )
    predicted_change_pct: float = Field(
        ..., 
        description="Predicted percentage change"
    )
    custom_take_profit_pct: Optional[float] = Field(
        None, 
        description="Custom take profit percentage",
        ge=0.0
    )
    
    class Config:
        schema_extra = {
            "example": {
                "entry_price": 150.75,
                "prediction_confidence": 0.85,
                "predicted_change_pct": 2.5,
                "custom_take_profit_pct": 0.05
            }
        }


class TakeProfitResponse(BaseModel):
    """Response schema for take profit calculation"""
    entry_price: float = Field(..., description="Entry price for the position")
    take_profit_price: float = Field(..., description="Calculated take profit price")
    take_profit_pct: float = Field(..., description="Take profit as percentage of entry price")
    confidence: float = Field(..., description="Confidence level used in calculation")


class CircuitBreakerResponse(BaseModel):
    """Response schema for circuit breaker check"""
    circuit_breaker_triggered: bool = Field(..., description="Whether the circuit breaker is triggered")
    account_id: Optional[int] = Field(None, description="Trading account ID")
    realized_pnl: Optional[float] = Field(None, description="Realized profit/loss")
    unrealized_pnl: Optional[float] = Field(None, description="Unrealized profit/loss")
    total_pnl: Optional[float] = Field(None, description="Total profit/loss")
    pnl_pct: Optional[float] = Field(None, description="Profit/loss as percentage of account equity")
    threshold: Optional[float] = Field(None, description="Circuit breaker threshold")
    lookback_days: Optional[int] = Field(None, description="Number of days looked back")
    error: Optional[str] = Field(None, description="Error message if check failed")


class CustomRiskParams(BaseModel):
    """Custom risk parameters for trade plan"""
    max_position_size: Optional[float] = Field(
        None, 
        description="Maximum position size as percentage of portfolio",
        ge=0.0,
        le=1.0
    )
    stop_loss_pct: Optional[float] = Field(
        None, 
        description="Custom stop loss percentage",
        ge=0.0,
        le=0.5
    )
    take_profit_pct: Optional[float] = Field(
        None, 
        description="Custom take profit percentage",
        ge=0.0
    )
    confidence_threshold: Optional[float] = Field(
        None, 
        description="Minimum confidence threshold for trading",
        ge=0.0,
        le=1.0
    )


class TradePlanRequest(BaseModel):
    """Request schema for trade plan generation"""
    account_id: int = Field(..., description="Trading account ID")
    ticker: str = Field(..., description="Stock ticker")
    trade_id: Optional[int] = Field(None, description="Insider trade ID for prediction")
    prediction: Optional[Dict[str, Any]] = Field(None, description="Prediction data if already available")
    custom_params: Optional[CustomRiskParams] = Field(None, description="Custom risk parameters")
    
    class Config:
        schema_extra = {
            "example": {
                "account_id": 1,
                "ticker": "AAPL",
                "trade_id": 123,
                "custom_params": {
                    "max_position_size": 0.05,
                    "stop_loss_pct": 0.03,
                    "take_profit_pct": 0.05,
                    "confidence_threshold": 0.7
                }
            }
        }
    
    @validator('prediction', 'trade_id')
    def validate_prediction_or_trade_id(cls, v, values):
        """Validate that either prediction or trade_id is provided"""
        if 'prediction' in values and values['prediction'] is not None:
            return v
        if 'trade_id' in values and values['trade_id'] is not None:
            return v
        if v is None and ('prediction' not in values or values['prediction'] is None) and ('trade_id' not in values or values['trade_id'] is None):
            raise ValueError('Either prediction or trade_id must be provided')
        return v


class OrderInfo(BaseModel):
    """Order information for trade plan"""
    side: str = Field(..., description="Order side (buy or sell)")
    quantity: int = Field(..., description="Number of shares to trade")
    max_value: float = Field(..., description="Maximum dollar value of the trade")
    type: str = Field(..., description="Order type (market, limit, etc.)")
    time_in_force: str = Field(..., description="Time in force (day, gtc, etc.)")


class RiskManagementInfo(BaseModel):
    """Risk management information for trade plan"""
    entry_price: float = Field(..., description="Entry price for the position")
    stop_loss_price: float = Field(..., description="Stop loss price")
    take_profit_price: float = Field(..., description="Take profit price")
    stop_loss_pct: float = Field(..., description="Stop loss as percentage of entry price")
    take_profit_pct: float = Field(..., description="Take profit as percentage of entry price")
    position_size_pct: float = Field(..., description="Position size as percentage of portfolio")
    risk_reward_ratio: float = Field(..., description="Risk-reward ratio")


class TradePlanResponse(BaseModel):
    """Response schema for trade plan generation"""
    success: bool = Field(..., description="Whether the trade plan was generated successfully")
    account_id: Optional[int] = Field(None, description="Trading account ID")
    ticker: Optional[str] = Field(None, description="Stock ticker")
    prediction: Optional[Dict[str, Any]] = Field(None, description="Prediction data")
    order: Optional[OrderInfo] = Field(None, description="Order information")
    risk_management: Optional[RiskManagementInfo] = Field(None, description="Risk management information")
    market_condition: Optional[str] = Field(None, description="Market condition if adjusted")
    recommendation: Optional[str] = Field(None, description="Trading recommendation")
    error: Optional[str] = Field(None, description="Error message if generation failed")


class MarketAdjustmentRequest(BaseModel):
    """Request schema for market condition adjustment"""
    trade_plan: Dict[str, Any] = Field(..., description="Original trade plan")
    market_condition: MarketCondition = Field(..., description="Market condition")
    
    class Config:
        schema_extra = {
            "example": {
                "trade_plan": {
                    "success": True,
                    "account_id": 1,
                    "ticker": "AAPL",
                    "prediction": {
                        "direction": "up",
                        "confidence": 0.85,
                        "predicted_change_pct": 2.5
                    },
                    "order": {
                        "side": "buy",
                        "quantity": 10,
                        "max_value": 1500.0,
                        "type": "limit",
                        "time_in_force": "day"
                    },
                    "risk_management": {
                        "entry_price": 150.75,
                        "stop_loss_price": 146.23,
                        "take_profit_price": 158.29,
                        "stop_loss_pct": 0.03,
                        "take_profit_pct": 0.05,
                        "position_size_pct": 0.05,
                        "risk_reward_ratio": 1.67
                    },
                    "recommendation": "Trade meets risk management criteria"
                },
                "market_condition": "bullish"
            }
        }
