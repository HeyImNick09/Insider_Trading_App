"""
Risk Management API Endpoints for Insider Trading Application
"""
import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body
from pydantic import BaseModel

# Import risk management
from risk_management import (
    RiskManager, RiskManagementConfig, PositionSizingConfig,
    StopLossConfig, TakeProfitConfig, CircuitBreakerConfig
)

# Import auth
from auth import get_current_active_user, has_role, User

# Configure logging
logger = logging.getLogger("risk_management_api")

# Create router
router = APIRouter(
    prefix="/risk",
    tags=["Risk Management"],
    responses={
        404: {"description": "Not found"},
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"}
    }
)

# Global risk manager instance
_risk_manager = RiskManager()

# Models
class RiskEvaluationRequest(BaseModel):
    """Risk evaluation request"""
    signal: Dict[str, Any]
    market_data: Dict[str, Any]
    account_info: Dict[str, Any]

class RiskMetricsResponse(BaseModel):
    """Risk metrics response"""
    daily_pnl: float
    weekly_pnl: float
    monthly_pnl: float
    consecutive_losses: int
    sector_exposure: Dict[str, float]
    stock_exposure: Dict[str, float]
    circuit_breaker_status: tuple

class TradeResultRequest(BaseModel):
    """Trade result request"""
    symbol: str
    sector: str
    pnl_percentage: float
    position_size_percentage: float
    entry_price: float
    exit_price: float
    entry_time: str
    exit_time: str
    signal_type: str
    confidence: float

# Dependency to get risk manager
def get_risk_manager():
    """Get risk manager instance"""
    return _risk_manager

@router.post(
    "/evaluate",
    response_model=Dict[str, Any],
    summary="Evaluate trading signal risk",
    description="Evaluates a trading signal and applies risk management rules"
)
async def evaluate_risk(
    request: RiskEvaluationRequest,
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader"]))
):
    """
    Evaluate trading signal risk
    
    Args:
        request: Risk evaluation request
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Enhanced signal with risk management
    """
    try:
        enhanced_signal = risk_manager.evaluate_trading_signal(
            signal=request.signal,
            market_data=request.market_data,
            account_info=request.account_info
        )
        
        return enhanced_signal
    except Exception as e:
        logger.error(f"Error evaluating risk: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error evaluating risk: {str(e)}")

@router.get(
    "/metrics",
    response_model=RiskMetricsResponse,
    summary="Get risk metrics",
    description="Returns current risk metrics"
)
async def get_risk_metrics(
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader", "viewer"]))
):
    """
    Get risk metrics
    
    Args:
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Risk metrics
    """
    try:
        metrics = risk_manager.get_risk_metrics()
        
        return metrics
    except Exception as e:
        logger.error(f"Error getting risk metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting risk metrics: {str(e)}")

@router.post(
    "/trade-result",
    response_model=Dict[str, Any],
    summary="Update trade result",
    description="Updates trade history with a new trade result"
)
async def update_trade_result(
    request: TradeResultRequest,
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader"]))
):
    """
    Update trade result
    
    Args:
        request: Trade result request
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Success message
    """
    try:
        # Convert request to dict
        trade_result = request.dict()
        
        # Update trade history
        risk_manager.update_trade_history(trade_result)
        
        return {"message": "Trade result updated successfully"}
    except Exception as e:
        logger.error(f"Error updating trade result: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating trade result: {str(e)}")

@router.put(
    "/profile/{risk_profile}",
    response_model=Dict[str, Any],
    summary="Update risk profile",
    description="Updates the risk profile (conservative/moderate/aggressive)"
)
async def update_risk_profile(
    risk_profile: str = Path(..., description="Risk profile (conservative/moderate/aggressive)"),
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader"]))
):
    """
    Update risk profile
    
    Args:
        risk_profile: Risk profile (conservative/moderate/aggressive)
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Success message
    """
    try:
        # Validate risk profile
        if risk_profile not in ["conservative", "moderate", "aggressive"]:
            raise HTTPException(status_code=400, detail="Invalid risk profile")
        
        # Update risk profile
        risk_manager.adjust_risk_profile(risk_profile)
        
        return {
            "message": f"Risk profile updated to {risk_profile}",
            "config": risk_manager.config.dict()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating risk profile: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating risk profile: {str(e)}")

@router.post(
    "/reset/daily",
    response_model=Dict[str, str],
    summary="Reset daily metrics",
    description="Resets daily risk metrics"
)
async def reset_daily_metrics(
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader"]))
):
    """
    Reset daily metrics
    
    Args:
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Success message
    """
    try:
        risk_manager.reset_daily_metrics()
        
        return {"message": "Daily metrics reset successfully"}
    except Exception as e:
        logger.error(f"Error resetting daily metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error resetting daily metrics: {str(e)}")

@router.post(
    "/reset/weekly",
    response_model=Dict[str, str],
    summary="Reset weekly metrics",
    description="Resets weekly risk metrics"
)
async def reset_weekly_metrics(
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader"]))
):
    """
    Reset weekly metrics
    
    Args:
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Success message
    """
    try:
        risk_manager.reset_weekly_metrics()
        
        return {"message": "Weekly metrics reset successfully"}
    except Exception as e:
        logger.error(f"Error resetting weekly metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error resetting weekly metrics: {str(e)}")

@router.post(
    "/reset/monthly",
    response_model=Dict[str, str],
    summary="Reset monthly metrics",
    description="Resets monthly risk metrics"
)
async def reset_monthly_metrics(
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin", "trader"]))
):
    """
    Reset monthly metrics
    
    Args:
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Success message
    """
    try:
        risk_manager.reset_monthly_metrics()
        
        return {"message": "Monthly metrics reset successfully"}
    except Exception as e:
        logger.error(f"Error resetting monthly metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error resetting monthly metrics: {str(e)}")

@router.put(
    "/config",
    response_model=Dict[str, Any],
    summary="Update risk management configuration",
    description="Updates the risk management configuration"
)
async def update_risk_config(
    config: RiskManagementConfig,
    risk_manager: RiskManager = Depends(get_risk_manager),
    current_user: User = Depends(has_role(["admin"]))
):
    """
    Update risk management configuration
    
    Args:
        config: Risk management configuration
        risk_manager: Risk manager instance
        current_user: Current user
        
    Returns:
        Updated configuration
    """
    try:
        # Update configuration
        risk_manager.config = config
        
        return {
            "message": "Risk management configuration updated successfully",
            "config": risk_manager.config.dict()
        }
    except Exception as e:
        logger.error(f"Error updating risk management configuration: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating risk management configuration: {str(e)}")
