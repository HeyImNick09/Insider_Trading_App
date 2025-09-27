"""
Simplified API server for testing endpoints.

This script creates a FastAPI server with mock endpoints that match the structure
of the original app/api and app/api/v1 endpoints.
"""
from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from pydantic import BaseModel

# Create FastAPI app
app = FastAPI(
    title="Insider Trading Application API",
    description="API for insider trading detection and trading automation",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create main API router
api_router = APIRouter(prefix="/api")

# Mock authentication dependency
async def get_current_user():
    return {"id": 1, "email": "test@example.com", "is_active": True}

# Mock response models
class UserResponse(BaseModel):
    id: int
    email: str
    is_active: bool

class TradeResponse(BaseModel):
    id: int
    symbol: str
    quantity: float
    price: float
    direction: str
    timestamp: datetime

class SignalResponse(BaseModel):
    id: int
    symbol: str
    signal_type: str
    confidence: float
    direction: str
    timestamp: datetime

class AccountResponse(BaseModel):
    id: int
    broker: str
    balance: float
    equity: float
    margin: float

# Original API endpoints
original_router = APIRouter()

@original_router.get("/auth/token", response_model=Dict[str, str])
async def get_token():
    return {"access_token": "mock_token", "token_type": "bearer"}

@original_router.get("/users/", response_model=List[UserResponse])
async def get_users(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "email": "user1@example.com", "is_active": True},
        {"id": 2, "email": "user2@example.com", "is_active": False}
    ]

@original_router.get("/filings/", response_model=List[Dict[str, Any]])
async def get_filings(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "company": "AAPL", "form_type": "4", "filing_date": "2025-09-01"},
        {"id": 2, "company": "MSFT", "form_type": "4", "filing_date": "2025-09-02"}
    ]

@original_router.get("/trades/", response_model=List[TradeResponse])
async def get_trades(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "symbol": "AAPL", "quantity": 100, "price": 150.0, "direction": "BUY", "timestamp": datetime.now()},
        {"id": 2, "symbol": "MSFT", "quantity": 50, "price": 300.0, "direction": "SELL", "timestamp": datetime.now()}
    ]

@original_router.get("/analytics/", response_model=Dict[str, Any])
async def get_analytics(current_user = Depends(get_current_user)):
    return {
        "total_trades": 100,
        "profitable_trades": 65,
        "win_rate": 0.65,
        "average_profit": 250.0,
        "average_loss": 150.0
    }

@original_router.get("/notifications/", response_model=List[Dict[str, Any]])
async def get_notifications(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "type": "TRADE", "message": "Trade executed", "read": False, "timestamp": datetime.now()},
        {"id": 2, "type": "ALERT", "message": "Price alert triggered", "read": True, "timestamp": datetime.now()}
    ]

@original_router.get("/predictions/", response_model=List[Dict[str, Any]])
async def get_predictions(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "symbol": "AAPL", "prediction": "UP", "confidence": 0.8, "timestamp": datetime.now()},
        {"id": 2, "symbol": "MSFT", "prediction": "DOWN", "confidence": 0.7, "timestamp": datetime.now()}
    ]

@original_router.get("/risk-management/", response_model=Dict[str, Any])
async def get_risk_management(current_user = Depends(get_current_user)):
    return {
        "max_position_size": 0.05,
        "max_portfolio_risk": 0.02,
        "stop_loss_percent": 0.03,
        "take_profit_percent": 0.05
    }

@original_router.get("/ml/", response_model=List[Dict[str, Any]])
async def get_ml_models(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "name": "Price Prediction", "accuracy": 0.75, "last_trained": "2025-09-01"},
        {"id": 2, "name": "Sentiment Analysis", "accuracy": 0.82, "last_trained": "2025-09-02"}
    ]

# V1 API endpoints
v1_router = APIRouter(prefix="/v1")

@v1_router.get("/anomalies/", response_model=List[Dict[str, Any]])
async def get_anomalies(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "type": "PRICE_SPIKE", "symbol": "AAPL", "severity": "HIGH", "timestamp": datetime.now()},
        {"id": 2, "type": "VOLUME_SURGE", "symbol": "MSFT", "severity": "MEDIUM", "timestamp": datetime.now()}
    ]

@v1_router.get("/health/", response_model=Dict[str, Any])
async def get_health():
    # Always return healthy status for the dashboard indicator
    return {
        "status": "healthy",
        "version": "1.0.0",
        "uptime": "1d 2h 34m",
        "database": "connected",
        "api_status": "operational",
        "services": {
            "database": "operational",
            "broker_connections": "operational",
            "market_data": "operational",
            "authentication": "operational"
        }
    }

@v1_router.get("/metrics/", response_model=Dict[str, Any])
async def get_metrics(current_user = Depends(get_current_user)):
    return {
        "api_calls": 1250,
        "active_users": 42,
        "response_time_ms": 125,
        "error_rate": 0.02
    }

@v1_router.get("/brokers/", response_model=List[Dict[str, Any]])
async def get_brokers(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "name": "Alpaca", "status": "connected", "last_sync": datetime.now()},
        {"id": 2, "name": "Interactive Brokers", "status": "connected", "last_sync": datetime.now()},
        {"id": 3, "name": "TD Ameritrade", "status": "disconnected", "last_sync": None}
    ]

@v1_router.get("/accounts/", response_model=List[AccountResponse])
async def get_accounts(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "broker": "Alpaca", "balance": 10000.0, "equity": 12000.0, "margin": 5000.0},
        {"id": 2, "broker": "Interactive Brokers", "balance": 25000.0, "equity": 27500.0, "margin": 10000.0}
    ]

@v1_router.get("/positions/", response_model=List[Dict[str, Any]])
async def get_positions(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "symbol": "AAPL", "quantity": 100, "entry_price": 150.0, "current_price": 160.0, "profit_loss": 1000.0},
        {"id": 2, "symbol": "MSFT", "quantity": 50, "entry_price": 280.0, "current_price": 300.0, "profit_loss": 1000.0}
    ]

@v1_router.get("/orders/", response_model=List[Dict[str, Any]])
async def get_orders(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "symbol": "AAPL", "quantity": 100, "price": 150.0, "type": "MARKET", "status": "FILLED"},
        {"id": 2, "symbol": "MSFT", "quantity": 50, "price": 300.0, "type": "LIMIT", "status": "OPEN"}
    ]

# Additional API endpoints
@v1_router.get("/paper-trading/status", response_model=Dict[str, Any])
async def get_paper_trading_status():
    return {
        "status": "connected",
        "market_status": "open",
        "last_update": datetime.now().isoformat()
    }

@v1_router.get("/paper-trading/account", response_model=Dict[str, Any])
async def get_paper_trading_account(current_user = Depends(get_current_user)):
    return {
        "id": "paper_account",
        "cash": 10000.0,
        "portfolio_value": 15000.0,
        "buying_power": 20000.0
    }

@v1_router.get("/paper-trading/positions", response_model=List[Dict[str, Any]])
async def get_paper_trading_positions(current_user = Depends(get_current_user)):
    return [
        {"symbol": "AAPL", "qty": 100, "avg_price": 150.0, "market_value": 16000.0},
        {"symbol": "MSFT", "qty": 50, "avg_price": 280.0, "market_value": 15000.0}
    ]

@v1_router.get("/signals/", response_model=List[SignalResponse])
async def get_signals(current_user = Depends(get_current_user)):
    return [
        {"id": 1, "symbol": "AAPL", "signal_type": "INSIDER_BUY", "confidence": 0.85, "direction": "BUY", "timestamp": datetime.now()},
        {"id": 2, "symbol": "MSFT", "signal_type": "EARNINGS_BEAT", "confidence": 0.75, "direction": "BUY", "timestamp": datetime.now()}
    ]

@v1_router.post("/signals/filter", response_model=List[SignalResponse])
async def filter_signals(filter_data: Dict[str, Any], current_user = Depends(get_current_user)):
    return [
        {"id": 1, "symbol": "AAPL", "signal_type": "INSIDER_BUY", "confidence": 0.85, "direction": "BUY", "timestamp": datetime.now()},
        {"id": 2, "symbol": "MSFT", "signal_type": "EARNINGS_BEAT", "confidence": 0.75, "direction": "BUY", "timestamp": datetime.now()}
    ]

@v1_router.get("/signals/types", response_model=List[str])
async def get_signal_types(current_user = Depends(get_current_user)):
    return ["INSIDER_BUY", "INSIDER_SELL", "EARNINGS_BEAT", "EARNINGS_MISS", "ANALYST_UPGRADE", "ANALYST_DOWNGRADE"]

@v1_router.put("/risk/config", response_model=Dict[str, Any])
async def update_risk_config(config_data: Dict[str, Any], current_user = Depends(get_current_user)):
    return {
        "max_position_size": config_data.get("max_position_size", 0.05),
        "max_portfolio_risk": config_data.get("max_portfolio_risk", 0.02),
        "stop_loss_percent": config_data.get("stop_loss_percent", 0.03),
        "take_profit_percent": config_data.get("take_profit_percent", 0.05)
    }

# Include routers
api_router.include_router(original_router)
api_router.include_router(v1_router)
app.include_router(api_router)

# Root endpoint
@app.get("/")
async def root():
    return {
        "name": "Insider Trading Application API",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "online"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("test_api_server:app", host="0.0.0.0", port=8000, reload=True)
