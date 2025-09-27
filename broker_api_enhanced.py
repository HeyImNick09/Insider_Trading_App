"""
Enhanced Broker API Endpoints for Insider Trading Application

This module provides FastAPI endpoints for broker operations with failover support.
"""
import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body
from pydantic import BaseModel, Field

# Import broker manager
from enhanced_broker_manager import EnhancedBrokerManager

# Configure logging
logger = logging.getLogger("broker_api_enhanced")

# Create router
router = APIRouter(
    prefix="/broker",
    tags=["broker"],
    responses={404: {"description": "Not found"}},
)

# Models
class BrokerConnectionRequest(BaseModel):
    """Model for broker connection request"""
    broker_type: str = Field(..., description="Type of broker (alpaca, interactive_brokers, td_ameritrade, yfinance)")
    api_key: Optional[str] = Field(None, description="API key for broker")
    api_secret: Optional[str] = Field(None, description="API secret for broker")
    refresh_token: Optional[str] = Field(None, description="Refresh token for OAuth2 authentication")
    sandbox_mode: bool = Field(True, description="Whether to use sandbox mode")
    is_default: bool = Field(False, description="Whether this broker should be the default")
    is_default_market_data: bool = Field(False, description="Whether this broker should be the default for market data")
    trading_priority: int = Field(100, description="Priority for trading operations (lower = higher priority)")
    market_data_priority: int = Field(100, description="Priority for market data operations (lower = higher priority)")

class OrderRequest(BaseModel):
    """Model for order request"""
    symbol: str = Field(..., description="Symbol to trade")
    qty: float = Field(..., description="Quantity to trade")
    side: str = Field(..., description="Order side (buy/sell)")
    order_type: str = Field(..., description="Order type (market/limit/stop/etc)")
    time_in_force: str = Field("day", description="Time in force (day/gtc/etc)")
    limit_price: Optional[float] = Field(None, description="Limit price for limit orders")
    stop_price: Optional[float] = Field(None, description="Stop price for stop orders")
    broker_name: Optional[str] = Field(None, description="Name of broker to use, or None for failover")

class MarketDataRequest(BaseModel):
    """Model for market data request"""
    symbol: str = Field(..., description="Symbol to get data for")
    timeframe: str = Field("1D", description="Timeframe for data")
    limit: int = Field(100, description="Maximum number of data points")
    broker_name: Optional[str] = Field(None, description="Name of broker to use, or None for failover")

class CompanyInfoRequest(BaseModel):
    """Model for company info request"""
    symbol: str = Field(..., description="Symbol to get company info for")
    broker_name: Optional[str] = Field(None, description="Name of broker to use, or None for failover")

class TradingSignalRequest(BaseModel):
    """Model for trading signal request"""
    symbol: str = Field(
        ..., 
        description="Symbol to generate signal for",
        example="AAPL",
        min_length=1,
        max_length=10
    )
    filing_type: str = Field(
        ..., 
        description="Type of insider filing (Form 4, Form 144, etc.)",
        example="Form 4",
        pattern="^(Form 4|Form 144|Schedule 13D|Schedule 13G)$"
    )
    transaction_type: str = Field(
        ..., 
        description="Type of insider transaction (P=Purchase, S=Sale)",
        example="P",
        pattern="^[PS]$"
    )
    shares: int = Field(
        ..., 
        description="Number of shares in transaction",
        example=10000,
        gt=0
    )
    price: float = Field(
        ..., 
        description="Price of transaction",
        example=150.75,
        gt=0
    )
    insider_name: str = Field(
        ..., 
        description="Name of insider",
        example="John Smith",
        min_length=2
    )
    position: str = Field(
        ..., 
        description="Position of insider (CEO, CFO, Director, etc.)",
        example="CEO",
        min_length=2
    )
    risk_profile: str = Field(
        "moderate", 
        description="Risk profile (conservative/moderate/aggressive)",
        example="moderate",
        pattern="^(conservative|moderate|aggressive)$"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "symbol": "AAPL",
                "filing_type": "Form 4",
                "transaction_type": "P",
                "shares": 10000,
                "price": 150.75,
                "insider_name": "Tim Cook",
                "position": "CEO",
                "risk_profile": "moderate"
            }
        }

# Dependency to get broker manager
def get_broker_manager():
    """Get broker manager instance"""
    # In a real application, you would get this from a dependency injection system
    # or create a singleton instance
    # Import the main app's broker manager to avoid duplication
    from main import get_broker_manager as main_get_broker_manager
    return main_get_broker_manager()

@router.post(
    "/connect",
    response_model=Dict[str, Any],
    summary="Connect to a broker",
    description="Connects to a broker and adds it to the broker manager"
)
async def connect_broker(
    request: BrokerConnectionRequest,
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Connect to a broker
    
    Args:
        request: Broker connection request
        broker_manager: Broker manager instance
        
    Returns:
        Connection result
    """
    try:
        # Create broker instance based on type
        if request.broker_type == "alpaca":
            from broker_integration import AlpacaBroker
            broker = AlpacaBroker(
                api_key=request.api_key or "",
                api_secret=request.api_secret or "",
                sandbox_mode=request.sandbox_mode
            )
        elif request.broker_type == "interactive_brokers":
            from broker_integration import InteractiveBrokersBroker
            broker = InteractiveBrokersBroker(
                api_key=request.api_key or "",
                api_secret=request.api_secret or "",
                sandbox_mode=request.sandbox_mode
            )
        elif request.broker_type == "td_ameritrade":
            from broker_integration import TDAmeritradeAPI
            broker = TDAmeritradeAPI(
                client_id=request.api_key or "",
                refresh_token=request.refresh_token or "",
                redirect_uri="https://localhost",
                sandbox_mode=request.sandbox_mode
            )
        elif request.broker_type == "yfinance":
            from yfinance_api import YFinanceAPI
            broker = YFinanceAPI()
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported broker type: {request.broker_type}")
        
        # Generate a unique name if this broker type already exists
        base_name = request.broker_type
        name = base_name
        counter = 1
        
        while name in broker_manager.brokers:
            name = f"{base_name}_{counter}"
            counter += 1
        
        # Add broker to manager
        broker_manager.add_broker(
            name=name,
            broker=broker,
            is_default=request.is_default,
            is_default_market_data=request.is_default_market_data,
            trading_priority=request.trading_priority,
            market_data_priority=request.market_data_priority
        )
        
        # Authenticate with broker
        is_authenticated = broker.authenticate()
        
        # Format response
        response = {
            "broker_name": name,
            "broker_type": request.broker_type,
            "authenticated": is_authenticated,
            "is_default": request.is_default,
            "is_default_market_data": request.is_default_market_data,
            "trading_priority": request.trading_priority,
            "market_data_priority": request.market_data_priority,
            "message": f"Broker {name} {'authenticated successfully' if is_authenticated else 'failed to authenticate'}"
        }
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error connecting to broker: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error connecting to broker: {str(e)}")

@router.get(
    "/list",
    response_model=Dict[str, Any],
    summary="List all connected brokers",
    description="Returns a list of all connected brokers"
)
async def list_brokers(
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    List all connected brokers
    
    Args:
        broker_manager: Broker manager instance
        
    Returns:
        List of connected brokers
    """
    try:
        # Get broker status
        status = broker_manager.get_broker_status()
        
        # Find default brokers from priority lists
        default_trading_broker = broker_manager.trading_priority[0] if broker_manager.trading_priority else None
        default_market_data_broker = broker_manager.market_data_priority[0] if broker_manager.market_data_priority else None
        
        # Format response
        response = {
            "brokers": status,
            "default_broker": default_trading_broker,
            "default_market_data_source": default_market_data_broker,
            "count": len(status["brokers"])
        }
        
        return response
    except Exception as e:
        logger.error(f"Error listing brokers: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing brokers: {str(e)}")

@router.get(
    "/account-info",
    response_model=Dict[str, Any],
    summary="Get account information",
    description="Returns account information from a broker"
)
async def get_account_info(
    broker_name: Optional[str] = Query(None, description="Name of broker to use, or None for failover"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Get account information
    
    Args:
        broker_name: Name of broker to use, or None for failover
        broker_manager: Broker manager instance
        
    Returns:
        Account information
    """
    try:
        # Get account info
        account_info = broker_manager.get_account_info(broker_name)
        
        # Check for error
        if isinstance(account_info, dict) and "error" in account_info:
            raise HTTPException(status_code=500, detail=account_info["error"])
        
        return account_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting account info: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting account info: {str(e)}")

@router.get(
    "/positions",
    response_model=List[Dict[str, Any]],
    summary="Get positions",
    description="Returns positions from a broker"
)
async def get_positions(
    broker_name: Optional[str] = Query(None, description="Name of broker to use, or None for failover"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Get positions
    
    Args:
        broker_name: Name of broker to use, or None for failover
        broker_manager: Broker manager instance
        
    Returns:
        List of positions
    """
    try:
        # Get positions
        positions = broker_manager.get_positions(broker_name)
        
        # Check for error
        if isinstance(positions, list) and len(positions) > 0 and isinstance(positions[0], dict) and "error" in positions[0]:
            raise HTTPException(status_code=500, detail=positions[0]["error"])
        
        return positions
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting positions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting positions: {str(e)}")

@router.get(
    "/orders",
    response_model=List[Dict[str, Any]],
    summary="Get orders",
    description="Returns orders from a broker"
)
async def get_orders(
    status: Optional[str] = Query(None, description="Filter orders by status"),
    broker_name: Optional[str] = Query(None, description="Name of broker to use, or None for failover"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Get orders
    
    Args:
        status: Filter orders by status
        broker_name: Name of broker to use, or None for failover
        broker_manager: Broker manager instance
        
    Returns:
        List of orders
    """
    try:
        # Get orders
        orders = broker_manager.get_orders(status, broker_name)
        
        # Check for error
        if isinstance(orders, list) and len(orders) > 0 and isinstance(orders[0], dict) and "error" in orders[0]:
            raise HTTPException(status_code=500, detail=orders[0]["error"])
        
        return orders
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting orders: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting orders: {str(e)}")

@router.post(
    "/order",
    response_model=Dict[str, Any],
    summary="Place an order",
    description="Places an order with a broker"
)
async def place_order(
    request: OrderRequest,
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Place an order
    
    Args:
        request: Order request
        broker_manager: Broker manager instance
        
    Returns:
        Order information
    """
    try:
        # Place order
        order = broker_manager.place_order(
            symbol=request.symbol,
            qty=request.qty,
            side=request.side,
            order_type=request.order_type,
            time_in_force=request.time_in_force,
            limit_price=request.limit_price,
            stop_price=request.stop_price,
            broker_name=request.broker_name
        )
        
        # Check for error
        if isinstance(order, dict) and "error" in order:
            raise HTTPException(status_code=500, detail=order["error"])
        
        return order
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error placing order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error placing order: {str(e)}")

@router.delete(
    "/order/{order_id}",
    response_model=Dict[str, Any],
    summary="Cancel an order",
    description="Cancels an order with a broker"
)
async def cancel_order(
    order_id: str = Path(..., description="ID of the order to cancel"),
    broker_name: Optional[str] = Query(None, description="Name of broker to use, or None for failover"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Cancel an order
    
    Args:
        order_id: ID of the order to cancel
        broker_name: Name of broker to use, or None for failover
        broker_manager: Broker manager instance
        
    Returns:
        Cancellation result
    """
    try:
        # Cancel order
        result = broker_manager.cancel_order(order_id, broker_name)
        
        # Format response
        response = {
            "order_id": order_id,
            "cancelled": result,
            "message": f"Order {order_id} {'cancelled successfully' if result else 'failed to cancel'}"
        }
        
        return response
    except Exception as e:
        logger.error(f"Error cancelling order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error cancelling order: {str(e)}")

@router.post(
    "/market-data",
    response_model=List[Dict[str, Any]],
    summary="Get market data",
    description="Returns market data from a broker or market data source"
)
async def get_market_data(
    request: MarketDataRequest,
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Get market data
    
    Args:
        request: Market data request
        broker_manager: Broker manager instance
        
    Returns:
        List of market data points
    """
    try:
        # Get market data
        market_data = broker_manager.get_market_data(
            symbol=request.symbol,
            timeframe=request.timeframe,
            limit=request.limit,
            broker_name=request.broker_name
        )
        
        # Check for error
        if isinstance(market_data, list) and len(market_data) > 0 and isinstance(market_data[0], dict) and "error" in market_data[0]:
            raise HTTPException(status_code=500, detail=market_data[0]["error"])
        
        return market_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting market data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting market data: {str(e)}")

@router.post(
    "/company-info",
    response_model=Dict[str, Any],
    summary="Get company information",
    description="Returns company information for a symbol"
)
async def get_company_info(
    request: CompanyInfoRequest,
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Get company information
    
    Args:
        request: Company info request
        broker_manager: Broker manager instance
        
    Returns:
        Company information
    """
    try:
        # Get company info
        company_info = broker_manager.get_company_info(
            symbol=request.symbol,
            broker_name=request.broker_name
        )
        
        # Check for error
        if isinstance(company_info, dict) and "error" in company_info:
            raise HTTPException(status_code=500, detail=company_info["error"])
        
        return company_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting company info: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting company info: {str(e)}")

@router.post(
    "/trading-signal",
    response_model=Dict[str, Any],
    summary="Generate trading signal",
    description="Generates a trading signal based on insider filing",
    responses={
        200: {
            "description": "Successfully generated trading signal",
            "content": {
                "application/json": {
                    "example": {
                        "symbol": "AAPL",
                        "signal_type": "BUY",
                        "confidence": 0.85,
                        "position_size": 0.04,
                        "risk_level": "moderate",
                        "stop_loss": 142.50,
                        "take_profit": 165.75,
                        "trade_recommended": True,
                        "insider_name": "John Doe",
                        "transaction_value": 500000,
                        "recommendation": "Strong buy based on CEO purchase"
                    }
                }
            }
        },
        422: {
            "description": "Validation Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", "db_path"],
                                "msg": "field required",
                                "type": "value_error.missing"
                            }
                        ]
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Error generating trading signal: Database connection failed"
                    }
                }
            }
        }
    }
)
async def generate_trading_signal(
    request: TradingSignalRequest,
    db_path: str = Query(
        "./data/insider_trading.db", 
        description="Path to the insider trading database file"
    ),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Generate trading signal
    
    Args:
        request: Trading signal request
        broker_manager: Broker manager instance
        
    Returns:
        Trading signal
    """
    try:
        # Import signal generator
        from broker_integration_part2 import InsiderTradingSignalGenerator
        import os
        
        # Ensure database directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Create signal generator with database path
        signal_generator = InsiderTradingSignalGenerator(db_path=db_path)
        
        # Generate signal
        signal = {
            "symbol": request.symbol,
            "signal_type": "BUY" if request.transaction_type == "P" else "SELL",
            "confidence": 0.0,  # Will be calculated
            "position_size": 0.0,  # Will be calculated
            "risk_level": request.risk_profile,
            "trade_recommended": False,  # Default
            "insider_name": request.insider_name,
            "insider_position": request.position,
            "transaction_value": request.shares * request.price,
            "filing_type": request.filing_type
        }
        
        # Calculate insider weight based on position
        insider_weight = signal_generator._calculate_insider_weight(request.position)
        
        # Calculate confidence score
        confidence = signal_generator._calculate_signal_confidence(
            {
                "transaction_value": request.shares * request.price,
                "transaction_type": request.transaction_type
            },
            insider_weight
        )
        
        # Update signal with calculated values
        signal["confidence"] = confidence
        
        # Calculate position size based on confidence and risk profile
        max_position_size = 0.05  # Default 5%
        if request.risk_profile == "conservative":
            max_position_size = 0.03
        elif request.risk_profile == "aggressive":
            max_position_size = 0.08
            
        position_size = signal_generator._calculate_position_size(confidence, max_position_size)
        signal["position_size"] = position_size
        
        # Determine if trade is recommended
        threshold = 0.7  # Default threshold
        if request.risk_profile == "conservative":
            threshold = 0.8
        elif request.risk_profile == "aggressive":
            threshold = 0.6
            
        signal["trade_recommended"] = confidence >= threshold
        
        # Calculate stop loss and take profit levels
        risk_reward_ratio = 2.0  # Risk:Reward = 1:2
        volatility_factor = 0.03  # 3% volatility assumption
        
        if signal["signal_type"] == "BUY":
            signal["stop_loss"] = round(request.price * (1 - volatility_factor), 2)
            signal["take_profit"] = round(request.price * (1 + (volatility_factor * risk_reward_ratio)), 2)
        else:  # SELL
            signal["stop_loss"] = round(request.price * (1 + volatility_factor), 2)
            signal["take_profit"] = round(request.price * (1 - (volatility_factor * risk_reward_ratio)), 2)
        
        # Add recommendation text
        if signal["trade_recommended"]:
            strength = "Strong" if confidence > 0.8 else "Moderate"
            action = "buy" if signal["signal_type"] == "BUY" else "sell"
            signal["recommendation"] = f"{strength} {action} based on {request.position}'s {request.transaction_type == 'P' and 'purchase' or 'sale'}"
        else:
            signal["recommendation"] = "No trade recommended at this time based on signal confidence"
            
        return signal
    except Exception as e:
        logger.error(f"Error generating trading signal: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating trading signal: {str(e)}")

@router.post(
    "/execute-signal",
    response_model=Dict[str, Any],
    summary="Execute trading signal",
    description="Executes a trading signal by placing an order"
)
async def execute_trading_signal(
    request: TradingSignalRequest,
    broker_name: Optional[str] = Query(None, description="Name of broker to use, or None for failover"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Execute trading signal
    
    Args:
        request: Trading signal request
        broker_name: Name of broker to use, or None for failover
        broker_manager: Broker manager instance
        
    Returns:
        Execution result
    """
    try:
        # Import signal generator
        from broker_integration_part2 import InsiderTradingSignalGenerator
        
        # Create signal generator
        signal_generator = InsiderTradingSignalGenerator()
        
        # Generate signal
        signal = signal_generator.generate_signal(
            symbol=request.symbol,
            filing_type=request.filing_type,
            transaction_type=request.transaction_type,
            shares=request.shares,
            price=request.price,
            insider_name=request.insider_name,
            position=request.position,
            risk_profile=request.risk_profile
        )
        
        # Check if signal recommends a trade
        if not signal.get("trade_recommended", False):
            return {
                "executed": False,
                "message": "No trade recommended by signal",
                "signal": signal
            }
        
        # Extract order details from signal
        symbol = signal.get("symbol")
        side = signal.get("side")
        qty = signal.get("position_size", 0)
        order_type = "market"  # Default to market order
        
        # Place order
        order = broker_manager.place_order(
            symbol=symbol,
            qty=qty,
            side=side,
            order_type=order_type,
            broker_name=broker_name
        )
        
        # Format response
        response = {
            "executed": True,
            "message": f"Trading signal executed for {symbol}",
            "signal": signal,
            "order": order
        }
        
        return response
    except Exception as e:
        logger.error(f"Error executing trading signal: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error executing trading signal: {str(e)}")
