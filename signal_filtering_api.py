"""
Signal Filtering API Endpoints for Insider Trading Application
"""
import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body
from pydantic import BaseModel

# Import signal filtering
from signal_filtering import (
    SignalFilter, SignalFilterConfig, DateRangeFilter,
    ConfidenceFilter, PerformanceFilter, SignalTypeFilter,
    DirectionFilter, SymbolFilter, create_signal_filter
)

# Import auth
from auth import get_current_active_user, has_role, User

# Import API key auth for testing
from api_key_auth import get_test_user, MockUser as TestUser

# Import mock signals data
from mock_signals_data import MOCK_SIGNALS

# Configure logging
logger = logging.getLogger("signal_filtering_api")

# Mock signals database
_signals_db = MOCK_SIGNALS

# Create router
router = APIRouter(
    prefix="/signals",
    tags=["Trading Signals"],
    responses={
        404: {"description": "Not found"},
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"}
    }
)

# Models
class FilterRequest(BaseModel):
    """Filter request"""
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    last_n_days: Optional[int] = None
    min_confidence: Optional[float] = None
    max_confidence: Optional[float] = None
    min_pnl: Optional[float] = None
    max_pnl: Optional[float] = None
    profitable_only: Optional[bool] = None
    types: Optional[List[str]] = None
    exclude_types: Optional[List[str]] = None
    directions: Optional[List[str]] = None
    symbols: Optional[List[str]] = None
    exclude_symbols: Optional[List[str]] = None
    sectors: Optional[List[str]] = None
    exclude_sectors: Optional[List[str]] = None
    limit: Optional[int] = 100
    offset: Optional[int] = 0
    sort_by: Optional[str] = "date"
    sort_direction: Optional[str] = "desc"

class SignalResponse(BaseModel):
    """Signal response"""
    date: str
    symbol: str
    signal_type: str
    direction: str
    confidence: float
    result: str
    pnl: float
    sector: Optional[str] = None
    price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    risk_reward_ratio: Optional[float] = None
    position_size: Optional[float] = None
    trade_recommended: Optional[bool] = None

# Mock database for signals (in a real application, this would be a database)
_signals_db = [
    {
        "date": "2025-09-03",
        "symbol": "AMZN",
        "signal_type": "Insider Buy",
        "direction": "BUY",
        "confidence": 0.89,
        "result": "Profitable",
        "pnl": 0.042,
        "sector": "Technology",
        "price": 178.25,
        "stop_loss": 170.50,
        "take_profit": 190.00,
        "risk_reward_ratio": 1.5,
        "position_size": 5000.00,
        "trade_recommended": True
    },
    {
        "date": "2025-09-02",
        "symbol": "META",
        "signal_type": "Earnings Beat",
        "direction": "BUY",
        "confidence": 0.75,
        "result": "Profitable",
        "pnl": 0.028,
        "sector": "Technology",
        "price": 425.75,
        "stop_loss": 410.00,
        "take_profit": 450.00,
        "risk_reward_ratio": 1.5,
        "position_size": 4000.00,
        "trade_recommended": True
    },
    {
        "date": "2025-09-01",
        "symbol": "NFLX",
        "signal_type": "Analyst Downgrade",
        "direction": "SELL",
        "confidence": 0.65,
        "result": "Loss",
        "pnl": -0.015,
        "sector": "Entertainment",
        "price": 650.00,
        "stop_loss": 670.00,
        "take_profit": 620.00,
        "risk_reward_ratio": 1.5,
        "position_size": 3000.00,
        "trade_recommended": True
    },
    {
        "date": "2025-08-31",
        "symbol": "GOOGL",
        "signal_type": "Technical Pattern",
        "direction": "BUY",
        "confidence": 0.72,
        "result": "Profitable",
        "pnl": 0.031,
        "sector": "Technology",
        "price": 180.50,
        "stop_loss": 175.00,
        "take_profit": 190.00,
        "risk_reward_ratio": 1.9,
        "position_size": 4500.00,
        "trade_recommended": True
    },
    {
        "date": "2025-08-30",
        "symbol": "JPM",
        "signal_type": "Insider Sell",
        "direction": "SELL",
        "confidence": 0.81,
        "result": "Profitable",
        "pnl": 0.023,
        "sector": "Financial",
        "price": 210.75,
        "stop_loss": 220.00,
        "take_profit": 200.00,
        "risk_reward_ratio": 1.1,
        "position_size": 5500.00,
        "trade_recommended": True
    },
    {
        "date": "2025-08-29",
        "symbol": "TSLA",
        "signal_type": "Insider Sell",
        "direction": "SELL",
        "confidence": 0.68,
        "result": "Profitable",
        "pnl": 0.012,
        "sector": "Automotive",
        "price": 150.75,
        "stop_loss": 160.00,
        "take_profit": 140.00,
        "risk_reward_ratio": 1.1,
        "position_size": 3000.00,
        "trade_recommended": True
    },
    {
        "date": "2025-08-28",
        "symbol": "NVDA",
        "signal_type": "Analyst Upgrade",
        "direction": "BUY",
        "confidence": 0.78,
        "result": "Profitable",
        "pnl": 0.035,
        "sector": "Semiconductors",
        "price": 125.50,
        "stop_loss": 120.00,
        "take_profit": 135.00,
        "risk_reward_ratio": 1.9,
        "position_size": 6000.00,
        "trade_recommended": True
    }
]

@router.get(
    "/",
    response_model=List[SignalResponse],
    summary="Get trading signals",
    description="Returns trading signals with optional filtering"
)
async def get_signals(
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    last_n_days: Optional[int] = Query(None, description="Last N days"),
    min_confidence: Optional[float] = Query(None, description="Minimum confidence"),
    max_confidence: Optional[float] = Query(None, description="Maximum confidence"),
    min_pnl: Optional[float] = Query(None, description="Minimum P&L"),
    max_pnl: Optional[float] = Query(None, description="Maximum P&L"),
    profitable_only: Optional[bool] = Query(None, description="Profitable signals only"),
    types: Optional[List[str]] = Query(None, description="Signal types"),
    exclude_types: Optional[List[str]] = Query(None, description="Exclude signal types"),
    directions: Optional[List[str]] = Query(None, description="Signal directions"),
    symbols: Optional[List[str]] = Query(None, description="Symbols"),
    exclude_symbols: Optional[List[str]] = Query(None, description="Exclude symbols"),
    sectors: Optional[List[str]] = Query(None, description="Sectors"),
    exclude_sectors: Optional[List[str]] = Query(None, description="Exclude sectors"),
    limit: int = Query(100, description="Limit"),
    offset: int = Query(0, description="Offset for pagination"),
    sort_by: str = Query("date", description="Field to sort by"),
    sort_direction: str = Query("desc", description="Sort direction (asc, desc)"),
    current_user: TestUser = Depends(get_test_user)
):
    """
    Get trading signals
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        last_n_days: Last N days
        min_confidence: Minimum confidence (0.0-1.0)
        max_confidence: Maximum confidence (0.0-1.0)
        min_pnl: Minimum P&L percentage
        max_pnl: Maximum P&L percentage
        profitable_only: Show only profitable signals
        signal_types: Signal types (comma-separated)
        exclude_types: Exclude signal types (comma-separated)
        directions: Directions (comma-separated, BUY/SELL)
        symbols: Symbols (comma-separated)
        exclude_symbols: Exclude symbols (comma-separated)
        sectors: Sectors (comma-separated)
        exclude_sectors: Exclude sectors (comma-separated)
        limit: Maximum number of signals to return
        offset: Offset for pagination
        sort_by: Field to sort by
        sort_direction: Sort direction (asc, desc)
        current_user: Current user
        
    Returns:
        List of signals
    """
    try:
        # Parse comma-separated values
        types = types.split(",") if types else []
        exclude_types_list = exclude_types.split(",") if exclude_types else []
        directions_list = directions.split(",") if directions else []
        symbols_list = symbols.split(",") if symbols else []
        exclude_symbols_list = exclude_symbols.split(",") if exclude_symbols else []
        sectors_list = sectors.split(",") if sectors else []
        exclude_sectors_list = exclude_sectors.split(",") if exclude_sectors else []
        
        # Create filter parameters with default values for required fields
        filter_params = {
            "start_date": start_date,
            "end_date": end_date,
            "last_n_days": last_n_days,
            "min_confidence": min_confidence if min_confidence is not None else 0.0,
            "max_confidence": max_confidence if max_confidence is not None else 1.0,
            "min_pnl": min_pnl if min_pnl is not None else -1.0,
            "max_pnl": max_pnl if max_pnl is not None else 1.0,
            "profitable_only": profitable_only if profitable_only is not None else False,
            "types": types,
            "exclude_types": exclude_types_list,
            "directions": directions_list,
            "symbols": symbols_list,
            "exclude_symbols": exclude_symbols_list,
            "sectors": sectors_list,
            "exclude_sectors": exclude_sectors_list,
            "limit": limit,
            "offset": offset,
            "sort_by": sort_by,
            "sort_direction": sort_direction
        }
        
        # Create signal filter
        signal_filter = create_signal_filter(filter_params)
        
        # Apply filters
        filtered_signals = signal_filter.apply_filters(_signals_db)
        
        return filtered_signals
    except Exception as e:
        logger.error(f"Error getting signals: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting signals: {str(e)}")

@router.post(
    "/filter",
    response_model=List[SignalResponse],
    summary="Filter trading signals",
    description="Filters trading signals using a filter request"
)
async def filter_signals(
    filter_request: FilterRequest,
    current_user: TestUser = Depends(get_test_user)
):
    """
    Filter trading signals
    
    Args:
        filter_request: Filter request
        current_user: Current user
        
    Returns:
        Filtered signals
    """
    try:
        # Convert request to dict
        filter_params = filter_request.dict(exclude_none=True)
        
        # Create signal filter
        signal_filter = create_signal_filter(filter_params)
        
        # Apply filters
        filtered_signals = signal_filter.apply_filters(_signals_db)
        
        return filtered_signals
    except Exception as e:
        logger.error(f"Error filtering signals: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error filtering signals: {str(e)}")

@router.get(
    "/types",
    response_model=List[str],
    summary="Get signal types",
    description="Returns all available signal types"
)
async def get_signal_types(
    current_user: TestUser = Depends(get_test_user)
):
    """
    Get signal types
    
    Args:
        current_user: Current user
        
    Returns:
        List of signal types
    """
    try:
        # Extract unique signal types
        signal_types = list(set(signal["signal_type"] for signal in _signals_db))
        
        return signal_types
    except Exception as e:
        logger.error(f"Error getting signal types: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting signal types: {str(e)}")

@router.get(
    "/sectors",
    response_model=List[str],
    summary="Get sectors",
    description="Returns all available sectors"
)
async def get_sectors(
    current_user: TestUser = Depends(get_test_user)
):
    """
    Get sectors
    
    Args:
        current_user: Current user
        
    Returns:
        List of sectors
    """
    try:
        # Extract unique sectors
        sectors = list(set(signal["sector"] for signal in _signals_db if "sector" in signal))
        
        return sectors
    except Exception as e:
        logger.error(f"Error getting sectors: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting sectors: {str(e)}")

@router.get(
    "/symbols",
    response_model=List[str],
    summary="Get symbols",
    description="Returns all available symbols"
)
async def get_symbols(
    current_user: TestUser = Depends(get_test_user)
):
    """
    Get symbols
    
    Args:
        current_user: Current user
        
    Returns:
        List of symbols
    """
    try:
        # Extract unique symbols
        symbols = list(set(signal["symbol"] for signal in _signals_db))
        
        return symbols
    except Exception as e:
        logger.error(f"Error getting symbols: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting symbols: {str(e)}")

@router.get(
    "/performance",
    response_model=Dict[str, Any],
    summary="Get signal performance metrics",
    description="Returns performance metrics for trading signals"
)
async def get_performance_metrics(
    current_user: TestUser = Depends(get_test_user)
):
    """
    Get performance metrics
    
    Args:
        current_user: Current user
        
    Returns:
        Performance metrics
    """
    try:
        # Calculate performance metrics
        total_signals = len(_signals_db)
        profitable_signals = sum(1 for signal in _signals_db if signal["pnl"] > 0)
        losing_signals = sum(1 for signal in _signals_db if signal["pnl"] < 0)
        
        win_rate = profitable_signals / total_signals if total_signals > 0 else 0
        
        avg_profit = sum(signal["pnl"] for signal in _signals_db if signal["pnl"] > 0) / profitable_signals if profitable_signals > 0 else 0
        avg_loss = sum(signal["pnl"] for signal in _signals_db if signal["pnl"] < 0) / losing_signals if losing_signals > 0 else 0
        
        profit_factor = abs(sum(signal["pnl"] for signal in _signals_db if signal["pnl"] > 0) / sum(signal["pnl"] for signal in _signals_db if signal["pnl"] < 0)) if sum(signal["pnl"] for signal in _signals_db if signal["pnl"] < 0) != 0 else float('inf')
        
        # Calculate performance by signal type
        performance_by_type = {}
        for signal in _signals_db:
            signal_type = signal["signal_type"]
            if signal_type not in performance_by_type:
                performance_by_type[signal_type] = {
                    "count": 0,
                    "profitable": 0,
                    "losing": 0,
                    "total_pnl": 0,
                    "avg_pnl": 0
                }
            
            performance_by_type[signal_type]["count"] += 1
            if signal["pnl"] > 0:
                performance_by_type[signal_type]["profitable"] += 1
            elif signal["pnl"] < 0:
                performance_by_type[signal_type]["losing"] += 1
            
            performance_by_type[signal_type]["total_pnl"] += signal["pnl"]
        
        # Calculate averages
        for signal_type, metrics in performance_by_type.items():
            metrics["avg_pnl"] = metrics["total_pnl"] / metrics["count"] if metrics["count"] > 0 else 0
            metrics["win_rate"] = metrics["profitable"] / metrics["count"] if metrics["count"] > 0 else 0
        
        return {
            "total_signals": total_signals,
            "profitable_signals": profitable_signals,
            "losing_signals": losing_signals,
            "win_rate": win_rate,
            "avg_profit": avg_profit,
            "avg_loss": avg_loss,
            "profit_factor": profit_factor,
            "performance_by_type": performance_by_type
        }
    except Exception as e:
        logger.error(f"Error getting performance metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting performance metrics: {str(e)}")
