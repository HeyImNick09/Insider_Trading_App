"""
API endpoints for risk management
"""
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.security import get_current_active_superuser, get_current_active_user
from app.db.session import get_db
from app.ml.predictive_analytics import predictive_analytics_service
from app.services.risk_management import risk_management_service
from app.models.user import User
from app.schemas.risk_management import (
    PositionSizeRequest,
    PositionSizeResponse,
    StopLossRequest,
    StopLossResponse,
    TakeProfitRequest,
    TakeProfitResponse,
    CircuitBreakerResponse,
    TradePlanRequest,
    TradePlanResponse,
    MarketAdjustmentRequest,
)

router = APIRouter()


@router.post("/position-size", response_model=PositionSizeResponse)
async def calculate_position_size(
    request: PositionSizeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Calculate appropriate position size based on account value and risk parameters
    """
    position_size = await risk_management_service.calculate_position_size(
        db,
        request.account_id,
        request.ticker,
        request.prediction_confidence,
        request.prediction_change_pct,
        request.max_position_size
    )
    
    if not position_size.get("success", False):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=position_size.get("error", "Failed to calculate position size")
        )
    
    return position_size


@router.post("/stop-loss", response_model=StopLossResponse)
async def calculate_stop_loss(
    request: StopLossRequest,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Calculate stop loss price based on entry price and risk parameters
    """
    stop_loss = await risk_management_service.calculate_stop_loss(
        request.entry_price,
        request.prediction_confidence,
        request.custom_stop_loss_pct
    )
    
    return stop_loss


@router.post("/take-profit", response_model=TakeProfitResponse)
async def calculate_take_profit(
    request: TakeProfitRequest,
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Calculate take profit price based on entry price and prediction
    """
    take_profit = await risk_management_service.calculate_take_profit(
        request.entry_price,
        request.prediction_confidence,
        request.predicted_change_pct,
        request.custom_take_profit_pct
    )
    
    return take_profit


@router.get("/circuit-breaker/{account_id}", response_model=CircuitBreakerResponse)
async def check_circuit_breaker(
    account_id: int,
    lookback_days: int = Query(1, ge=1, le=30),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Check if circuit breaker should be triggered based on recent losses
    """
    circuit_breaker = await risk_management_service.check_circuit_breaker(
        db,
        account_id,
        lookback_days
    )
    
    return circuit_breaker


@router.post("/trade-plan", response_model=TradePlanResponse)
async def generate_trade_plan(
    request: TradePlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Generate a comprehensive trade plan based on prediction and risk parameters
    """
    # First get the prediction if trade_id is provided
    if request.trade_id and not request.prediction:
        prediction = await predictive_analytics_service.predict_price_movement(db, request.trade_id)
        if not prediction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Could not generate prediction for trade ID {request.trade_id}"
            )
    else:
        prediction = request.prediction
        
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either trade_id or prediction must be provided"
        )
    
    trade_plan = await risk_management_service.generate_trade_plan(
        db,
        request.account_id,
        request.ticker,
        prediction,
        request.custom_params
    )
    
    return trade_plan


@router.post("/adjust-for-market", response_model=TradePlanResponse)
async def adjust_for_market_conditions(
    request: MarketAdjustmentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """
    Adjust trade plan based on overall market conditions
    """
    adjusted_plan = await risk_management_service.adjust_for_market_conditions(
        db,
        request.trade_plan,
        request.market_condition
    )
    
    return adjusted_plan
