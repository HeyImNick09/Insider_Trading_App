"""
API routes for paper trading functionality.
"""
import logging
from typing import Dict, List, Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Security
from fastapi.security import APIKeyHeader

from ..connectors.alpaca_connector import AlpacaConnector
from ..utils.signal_evaluator import SignalEvaluator
from ..utils.trade_executor import TradeExecutor
from ..utils.performance_tracker import PerformanceTracker
from ..config import settings
from .models import (
    OrderRequest, OrderResponse, PositionResponse, AccountResponse,
    PerformanceResponse, SignalPerformanceResponse, SectorPerformanceResponse,
    TradeHistoryResponse, StatusResponse, AutoTradingStatusResponse,
    SignalRequest, SignalResponse
)

logger = logging.getLogger(__name__)

# API key security
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)

# Create router
router = APIRouter(prefix="/paper-trading", tags=["Paper Trading"])

# Create instances
alpaca = AlpacaConnector(paper_trading=True)
evaluator = SignalEvaluator()
executor = TradeExecutor(alpaca, evaluator)
tracker = PerformanceTracker(alpaca)


async def verify_api_key(api_key: str = Security(API_KEY_HEADER)) -> bool:
    """
    Verify API key
    
    Args:
        api_key: API key from header
        
    Returns:
        True if valid, False otherwise
    """
    if not api_key:
        raise HTTPException(status_code=401, detail="API key is missing")
    
    # In a real implementation, you'd verify the API key against a database
    # For now, use a simple check against the configured API key
    valid_api_key = settings.API_KEY
    
    if api_key != valid_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return True


@router.get("/status", response_model=StatusResponse)
async def get_status():
    """Get paper trading status"""
    try:
        account = alpaca.get_account()
        return StatusResponse(
            status="connected",
            account_id=account["id"],
            cash=account["cash"],
            portfolio_value=account["portfolio_value"],
            trading_enabled=account["status"] == "ACTIVE"
        )
    except Exception as e:
        logger.error(f"Error getting paper trading status: {e}")
        return StatusResponse(
            status="error",
            message=str(e)
        )


@router.get("/account", response_model=AccountResponse)
async def get_account(api_key: bool = Depends(verify_api_key)):
    """Get paper trading account information"""
    try:
        return AccountResponse(**alpaca.get_account())
    except Exception as e:
        logger.error(f"Error getting account: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/positions", response_model=List[PositionResponse])
async def get_positions(api_key: bool = Depends(verify_api_key)):
    """Get current positions"""
    try:
        return [PositionResponse(**position) for position in alpaca.get_positions()]
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/orders", response_model=List[OrderResponse])
async def get_orders(
    status: str = Query("open"),
    api_key: bool = Depends(verify_api_key)
):
    """Get orders with specified status"""
    try:
        return [OrderResponse(**order) for order in alpaca.get_orders(status=status)]
    except Exception as e:
        logger.error(f"Error getting orders: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/orders", response_model=OrderResponse)
async def place_order(
    order: OrderRequest,
    api_key: bool = Depends(verify_api_key)
):
    """Place an order"""
    try:
        result = alpaca.place_order(
            symbol=order.symbol,
            qty=order.qty,
            side=order.side,
            order_type=order.order_type,
            time_in_force=order.time_in_force,
            limit_price=order.limit_price,
            stop_price=order.stop_price,
            client_order_id=order.client_order_id,
            extended_hours=order.extended_hours
        )
        return OrderResponse(**result)
    except Exception as e:
        logger.error(f"Error placing order: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/orders/{order_id}", response_model=Dict[str, bool])
async def cancel_order(
    order_id: str,
    api_key: bool = Depends(verify_api_key)
):
    """Cancel an order"""
    try:
        success = alpaca.cancel_order(order_id)
        return {"success": success}
    except Exception as e:
        logger.error(f"Error canceling order: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance", response_model=PerformanceResponse)
async def get_performance(
    period: str = Query("1M"),
    timeframe: str = Query("1D"),
    api_key: bool = Depends(verify_api_key)
):
    """Get portfolio performance metrics"""
    try:
        return PerformanceResponse(**tracker.get_portfolio_performance(period=period, timeframe=timeframe))
    except Exception as e:
        logger.error(f"Error getting performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/positions", response_model=List[PositionResponse])
async def get_position_performance(api_key: bool = Depends(verify_api_key)):
    """Get performance metrics for current positions"""
    try:
        return [PositionResponse(**position) for position in tracker.get_position_performance()]
    except Exception as e:
        logger.error(f"Error getting position performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/signals", response_model=Dict[str, SignalPerformanceResponse])
async def get_signal_performance(api_key: bool = Depends(verify_api_key)):
    """Get performance metrics by signal type"""
    try:
        signal_performance = tracker.get_signal_performance()
        return {
            signal_type: SignalPerformanceResponse(signal_type=signal_type, **metrics)
            for signal_type, metrics in signal_performance.items()
        }
    except Exception as e:
        logger.error(f"Error getting signal performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/sectors", response_model=Dict[str, SectorPerformanceResponse])
async def get_sector_performance(api_key: bool = Depends(verify_api_key)):
    """Get performance metrics by sector"""
    try:
        sector_performance = tracker.get_performance_by_sector()
        return {
            sector: SectorPerformanceResponse(sector=sector, **metrics)
            for sector, metrics in sector_performance.items()
        }
    except Exception as e:
        logger.error(f"Error getting sector performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trades", response_model=List[TradeHistoryResponse])
async def get_trade_history(
    limit: int = Query(100),
    api_key: bool = Depends(verify_api_key)
):
    """Get trade history"""
    try:
        trades = tracker.get_trade_history(limit=limit)
        return [TradeHistoryResponse(**trade) for trade in trades]
    except Exception as e:
        logger.error(f"Error getting trade history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-trading/start", response_model=Dict[str, str])
async def start_auto_trading(api_key: bool = Depends(verify_api_key)):
    """Start auto trading"""
    try:
        executor.start()
        return {"status": "started"}
    except Exception as e:
        logger.error(f"Error starting auto trading: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-trading/stop", response_model=Dict[str, str])
async def stop_auto_trading(api_key: bool = Depends(verify_api_key)):
    """Stop auto trading"""
    try:
        executor.stop()
        return {"status": "stopped"}
    except Exception as e:
        logger.error(f"Error stopping auto trading: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/auto-trading/status", response_model=AutoTradingStatusResponse)
async def get_auto_trading_status(api_key: bool = Depends(verify_api_key)):
    """Get auto trading status"""
    try:
        status = executor.get_status()
        return AutoTradingStatusResponse(
            status="running" if status["running"] else "stopped",
            **status
        )
    except Exception as e:
        logger.error(f"Error getting auto trading status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auto-trading/reset-circuit-breaker", response_model=Dict[str, str])
async def reset_circuit_breaker(api_key: bool = Depends(verify_api_key)):
    """Reset circuit breaker"""
    try:
        executor.reset_circuit_breaker()
        return {"status": "reset"}
    except Exception as e:
        logger.error(f"Error resetting circuit breaker: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/signals", response_model=SignalResponse)
async def process_signal(
    signal: SignalRequest,
    api_key: bool = Depends(verify_api_key)
):
    """Process a trading signal"""
    try:
        # Convert to dictionary
        signal_dict = signal.dict()
        
        # Evaluate signal
        filtered_signals = evaluator.filter_signals([signal_dict])
        
        if not filtered_signals:
            return SignalResponse(
                id=signal.id,
                symbol=signal.symbol,
                signal_type=signal.signal_type,
                direction=signal.direction,
                confidence=signal.confidence,
                generated_at=signal.generated_at,
                status="rejected",
                message="Signal did not pass filtering criteria"
            )
        
        # Get current positions
        positions = alpaca.get_positions()
        position_symbols = [p['symbol'] for p in positions]
        
        # Check if we already have a position in this symbol
        if signal.symbol in position_symbols:
            return SignalResponse(
                id=signal.id,
                symbol=signal.symbol,
                signal_type=signal.signal_type,
                direction=signal.direction,
                confidence=signal.confidence,
                generated_at=signal.generated_at,
                status="skipped",
                message="Position already exists for this symbol"
            )
        
        # Get account information
        account = alpaca.get_account()
        portfolio_value = account['portfolio_value']
        
        # Calculate position size
        position_size, position_metadata = evaluator.calculate_position_size(
            signal=signal_dict,
            portfolio_value=float(portfolio_value)
        )
        
        # Get current price
        latest_quote = alpaca.get_latest_quote(signal.symbol)
        current_price = latest_quote['ask_price']
        
        # Calculate quantity
        qty = int(position_size / current_price)
        
        if qty <= 0:
            return SignalResponse(
                id=signal.id,
                symbol=signal.symbol,
                signal_type=signal.signal_type,
                direction=signal.direction,
                confidence=signal.confidence,
                generated_at=signal.generated_at,
                status="rejected",
                message="Calculated quantity is zero or negative"
            )
        
        # Place order with risk management
        order_result = alpaca.place_order_with_risk_management(
            symbol=signal.symbol,
            side=signal.direction,
            qty=qty,
            confidence=signal.confidence
        )
        
        return SignalResponse(
            id=signal.id,
            symbol=signal.symbol,
            signal_type=signal.signal_type,
            direction=signal.direction,
            confidence=signal.confidence,
            generated_at=signal.generated_at,
            status="executed",
            message=f"Order placed: {order_result['primary_order']['id']}"
        )
    except Exception as e:
        logger.error(f"Error processing signal: {e}")
        return SignalResponse(
            id=signal.id,
            symbol=signal.symbol,
            signal_type=signal.signal_type,
            direction=signal.direction,
            confidence=signal.confidence,
            generated_at=signal.generated_at,
            status="error",
            message=str(e)
        )
