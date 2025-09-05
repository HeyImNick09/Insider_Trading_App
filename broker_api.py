"""
Broker API endpoints for the insider trading application.
This module provides FastAPI routes for interacting with broker integrations.
"""

import os
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field
import sqlite3
import logging

# Import broker integration components
from broker_integration import (
    BrokerInterface, 
    AlpacaAPI, 
    InteractiveBrokersAPI, 
    TDAmeritradeAPI, 
    BrokerManager,
    InsiderTradingSignalGenerator
)

# Import error handling
from error_handling import (
    AppException,
    handle_broker_error,
    log_request
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create API router
broker_router = APIRouter(prefix="/api/broker", tags=["broker"])

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Initialize broker manager
broker_manager = BrokerManager()

# Database path from environment or default
SQLITE_DB_PATH = os.environ.get("SQLITE_DB_PATH", "insider_trading.db")

# Initialize signal generator
signal_generator = InsiderTradingSignalGenerator(SQLITE_DB_PATH)

# Pydantic models for request/response validation
class BrokerCredentials(BaseModel):
    broker_type: str = Field(..., description="Type of broker: 'alpaca', 'interactive_brokers', or 'td_ameritrade'")
    api_key: str = Field(..., description="API key/client ID for broker authentication")
    api_secret: str = Field(..., description="API secret/token for broker authentication")
    redirect_uri: Optional[str] = Field(None, description="Redirect URI for OAuth2 (TD Ameritrade only)")
    broker_name: str = Field(..., description="Name to identify this broker connection")
    is_default: bool = Field(False, description="Set as default broker")
    sandbox_mode: bool = Field(True, description="Use sandbox/paper trading mode")

class OrderRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    quantity: float = Field(..., description="Order quantity")
    side: str = Field(..., description="Order side: buy, sell, sell_short, buy_to_cover")
    order_type: str = Field(..., description="Order type: market, limit, stop, stop_limit")
    time_in_force: str = Field("day", description="Time in force: day, gtc, fok, ioc")
    limit_price: Optional[float] = Field(None, description="Limit price for limit orders")
    stop_price: Optional[float] = Field(None, description="Stop price for stop orders")
    broker_name: Optional[str] = Field(None, description="Broker to use (default if not specified)")

class SignalRequest(BaseModel):
    days: int = Field(14, description="Number of days to look back for insider filings")
    risk_profile_id: Optional[int] = Field(None, description="Risk profile ID to use")
    custom_risk_profile: Optional[Dict[str, Any]] = Field(None, description="Custom risk profile parameters")

# Helper functions
def get_current_user_id(token: str = Depends(oauth2_scheme)) -> int:
    """Get current user ID from token"""
    # In a real implementation, this would validate the JWT token
    # For now, we'll return a placeholder user ID
    return 1

def get_user_risk_profile(user_id: int, risk_profile_id: Optional[int] = None) -> Dict[str, Any]:
    """Get user risk profile from database"""
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if risk_profile_id:
            # Get specific risk profile
            query = """
            SELECT * FROM risk_profiles 
            WHERE id = ? AND user_id = ?
            """
            cursor.execute(query, (risk_profile_id, user_id))
        else:
            # Get default risk profile
            query = """
            SELECT * FROM risk_profiles 
            WHERE user_id = ? 
            ORDER BY id DESC LIMIT 1
            """
            cursor.execute(query, (user_id,))
        
        profile = cursor.fetchone()
        conn.close()
        
        if profile:
            return dict(profile)
        else:
            # Return default risk profile
            return {
                "max_position_size": 0.05,
                "max_sector_exposure": 0.20,
                "min_transaction_value": 100000,
                "min_insider_title_weight": 0.7,
                "buy_threshold": 0.8,
                "sell_threshold": 0.7
            }
    except Exception as e:
        logger.error(f"Error getting risk profile: {str(e)}")
        return {
            "max_position_size": 0.05,
            "max_sector_exposure": 0.20,
            "min_transaction_value": 100000,
            "min_insider_title_weight": 0.7,
            "buy_threshold": 0.8,
            "sell_threshold": 0.7
        }

# API Routes
@broker_router.post("/connect", status_code=201)
async def connect_broker(
    credentials: BrokerCredentials,
    user_id: int = Depends(get_current_user_id)
):
    """Connect to a broker using API credentials"""
    try:
        # Create broker instance based on type
        if credentials.broker_type == "alpaca":
            broker = AlpacaAPI(
                api_key=credentials.api_key,
                api_secret=credentials.api_secret,
                sandbox_mode=credentials.sandbox_mode
            )
        elif credentials.broker_type == "interactive_brokers":
            broker = InteractiveBrokersAPI(
                api_key=credentials.api_key,
                api_secret=credentials.api_secret,
                sandbox_mode=credentials.sandbox_mode
            )
        elif credentials.broker_type == "td_ameritrade":
            if not credentials.redirect_uri:
                raise HTTPException(status_code=400, detail="Redirect URI required for TD Ameritrade")
            
            broker = TDAmeritradeAPI(
                client_id=credentials.api_key,
                refresh_token=credentials.api_secret,
                redirect_uri=credentials.redirect_uri,
                sandbox_mode=credentials.sandbox_mode
            )
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported broker type: {credentials.broker_type}")
        
        # Authenticate with broker
        if not broker.authenticate():
            raise HTTPException(status_code=401, detail="Failed to authenticate with broker")
        
        # Add broker to manager
        broker_manager.add_broker(
            name=credentials.broker_name,
            broker=broker,
            is_default=credentials.is_default
        )
        
        # Store broker connection in database (in a real implementation)
        # This would save the broker connection for the user
        
        return {
            "status": "success",
            "message": f"Connected to {credentials.broker_type} as {credentials.broker_name}",
            "is_default": credentials.is_default
        }
    except Exception as e:
        return handle_broker_error(e)

@broker_router.get("/brokers")
async def list_brokers(user_id: int = Depends(get_current_user_id)):
    """List all connected brokers"""
    try:
        brokers = broker_manager.list_brokers()
        default_broker = broker_manager.default_broker
        
        return {
            "brokers": brokers,
            "default_broker": default_broker
        }
    except Exception as e:
        return handle_broker_error(e)

@broker_router.get("/account")
async def get_account_info(
    broker_name: Optional[str] = None,
    user_id: int = Depends(get_current_user_id)
):
    """Get account information from broker"""
    try:
        account_info = broker_manager.get_account_info(broker_name)
        return account_info
    except Exception as e:
        return handle_broker_error(e)

@broker_router.get("/positions")
async def get_positions(
    broker_name: Optional[str] = None,
    user_id: int = Depends(get_current_user_id)
):
    """Get current positions from broker"""
    try:
        positions = broker_manager.get_positions(broker_name)
        return {"positions": positions}
    except Exception as e:
        return handle_broker_error(e)

@broker_router.get("/orders")
async def get_orders(
    status: Optional[str] = None,
    broker_name: Optional[str] = None,
    user_id: int = Depends(get_current_user_id)
):
    """Get orders from broker with optional status filter"""
    try:
        orders = broker_manager.get_orders(broker_name, status)
        return {"orders": orders}
    except Exception as e:
        return handle_broker_error(e)

@broker_router.post("/orders")
async def place_order(
    order: OrderRequest,
    user_id: int = Depends(get_current_user_id)
):
    """Place a new order with broker"""
    try:
        result = broker_manager.place_order(
            symbol=order.symbol,
            quantity=order.quantity,
            side=order.side,
            order_type=order.order_type,
            broker_name=order.broker_name,
            time_in_force=order.time_in_force,
            limit_price=order.limit_price,
            stop_price=order.stop_price
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
    except Exception as e:
        return handle_broker_error(e)

@broker_router.delete("/orders/{order_id}")
async def cancel_order(
    order_id: str,
    broker_name: Optional[str] = None,
    user_id: int = Depends(get_current_user_id)
):
    """Cancel an existing order"""
    try:
        success = broker_manager.cancel_order(order_id, broker_name)
        
        if not success:
            raise HTTPException(status_code=400, detail="Failed to cancel order")
        
        return {"status": "success", "message": f"Order {order_id} cancelled"}
    except Exception as e:
        return handle_broker_error(e)

@broker_router.get("/market-data/{symbol}")
async def get_market_data(
    symbol: str,
    timeframe: str = "1D",
    limit: int = 100,
    broker_name: Optional[str] = None,
    user_id: int = Depends(get_current_user_id)
):
    """Get market data for a symbol"""
    try:
        data = broker_manager.get_market_data(
            symbol=symbol,
            timeframe=timeframe,
            limit=limit,
            broker_name=broker_name
        )
        
        return {"data": data}
    except Exception as e:
        return handle_broker_error(e)

@broker_router.post("/signals")
async def generate_trading_signals(
    request: SignalRequest,
    user_id: int = Depends(get_current_user_id)
):
    """Generate trading signals based on insider filings"""
    try:
        # Get risk profile
        if request.custom_risk_profile:
            risk_profile = request.custom_risk_profile
        else:
            risk_profile = get_user_risk_profile(user_id, request.risk_profile_id)
        
        # Generate signals
        signals = signal_generator.generate_signals(risk_profile)
        
        return {
            "signals": signals,
            "count": len(signals),
            "risk_profile": risk_profile
        }
    except Exception as e:
        logger.error(f"Error generating signals: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate signals: {str(e)}")

@broker_router.post("/execute-signal")
async def execute_trading_signal(
    signal_id: int = Body(..., embed=True),
    broker_name: Optional[str] = Body(None, embed=True),
    user_id: int = Depends(get_current_user_id)
):
    """Execute a trading signal by placing an order"""
    try:
        # In a real implementation, we would retrieve the signal from the database
        # For now, we'll return a placeholder response
        return {
            "status": "success",
            "message": f"Signal {signal_id} execution initiated",
            "order_id": "placeholder-order-id"
        }
    except Exception as e:
        return handle_broker_error(e)
