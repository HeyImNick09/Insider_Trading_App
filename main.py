"""
Insider Trading Application - Main Application

This is the main entry point for the Insider Trading Application.
It integrates all components including:
- Broker integrations (Alpaca, Interactive Brokers, TD Ameritrade)
- YFinance market data integration
- Broker failover mechanism
- API endpoints
- Trading signal generation
"""
import os
import logging
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import broker components
from broker_integration import AlpacaBroker, InteractiveBrokersBroker, TDAmeritradeAPI, BrokerManager
from yfinance_api import YFinanceAPI
from enhanced_broker_manager import EnhancedBrokerManager
from broker_status_api import router as status_router
from broker_api_enhanced import router as broker_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("insider_trading_app.log")
    ]
)
logger = logging.getLogger("insider_trading_app")

# Global broker manager instance
broker_manager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events for the FastAPI application
    """
    # Startup: Initialize broker manager and connect to brokers
    global broker_manager
    broker_manager = initialize_broker_manager()
    logger.info("Broker manager initialized")
    
    yield
    
    # Shutdown: Clean up resources
    logger.info("Application shutting down")

def initialize_broker_manager() -> EnhancedBrokerManager:
    """
    Initialize the broker manager with all available brokers
    
    Returns:
        Configured EnhancedBrokerManager instance
    """
    # Create broker manager
    manager = EnhancedBrokerManager()
    
    # Try to initialize brokers from environment variables
    try:
        # Alpaca
        alpaca_api_key = os.environ.get("ALPACA_API_KEY", "")
        alpaca_api_secret = os.environ.get("ALPACA_API_SECRET", "")
        alpaca_sandbox = os.environ.get("ALPACA_SANDBOX", "true").lower() == "true"
        
        if alpaca_api_key and alpaca_api_secret:
            alpaca = AlpacaBroker(alpaca_api_key, alpaca_api_secret, alpaca_sandbox)
            manager.add_broker(
                name="alpaca",
                broker=alpaca,
                trading_priority=10,
                market_data_priority=30,
                is_default_for_trading=True
            )
            logger.info("Alpaca broker initialized")
        
        # Interactive Brokers
        ib_api_key = os.environ.get("IB_API_KEY", "")
        ib_api_secret = os.environ.get("IB_API_SECRET", "")
        ib_sandbox = os.environ.get("IB_SANDBOX", "true").lower() == "true"
        
        if ib_api_key and ib_api_secret:
            ib = InteractiveBrokersBroker(ib_api_key, ib_api_secret, ib_sandbox)
            manager.add_broker(
                name="interactive_brokers",
                broker=ib,
                trading_priority=20,
                market_data_priority=40
            )
            logger.info("Interactive Brokers broker initialized")
        
        # TD Ameritrade
        td_client_id = os.environ.get("TD_CLIENT_ID", "")
        td_refresh_token = os.environ.get("TD_REFRESH_TOKEN", "")
        td_redirect_uri = os.environ.get("TD_REDIRECT_URI", "https://localhost")
        td_sandbox = os.environ.get("TD_SANDBOX", "true").lower() == "true"
        
        if td_client_id and td_refresh_token:
            td = TDAmeritradeAPI(td_client_id, td_refresh_token, td_redirect_uri, td_sandbox)
            manager.add_broker(
                name="td_ameritrade",
                broker=td,
                trading_priority=30,
                market_data_priority=20
            )
            logger.info("TD Ameritrade broker initialized")
    
    except Exception as e:
        logger.error(f"Error initializing brokers from environment variables: {str(e)}")
    
    # Always add YFinance as it doesn't require authentication
    try:
        yfinance = YFinanceAPI()
        manager.add_broker(
            name="yfinance",
            broker=yfinance,
            trading_priority=999,
            market_data_priority=10,
            is_default_for_market_data=True
        )
        logger.info("YFinance market data provider initialized")
    except Exception as e:
        logger.error(f"Error initializing YFinance: {str(e)}")
    
    return manager

# Dependency to get broker manager
def get_broker_manager():
    """Get broker manager instance"""
    global broker_manager
    if broker_manager is None:
        broker_manager = initialize_broker_manager()
    return broker_manager

# Create FastAPI application
app = FastAPI(
    title="Insider Trading Application",
    description="Professional-grade trading application with broker integrations and failover support",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(status_router)
app.include_router(broker_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Insider Trading Application",
        "version": "1.0.0",
        "description": "Professional-grade trading application with broker integrations and failover support",
        "endpoints": {
            "broker_status": "/api/v1/broker-status",
            "broker_operations": "/api/v1/broker"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check if broker manager is initialized
        manager = get_broker_manager()
        
        # Get broker status
        status = manager.get_broker_status()
        
        # Count healthy brokers
        healthy_brokers = sum(1 for broker_name, broker_status in status["brokers"].items() if broker_status["status"] == "healthy")
        
        return {
            "status": "healthy",
            "broker_manager": "initialized",
            "total_brokers": len(status),
            "healthy_brokers": healthy_brokers
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    
    # Get port from environment variable or use default
    port = int(os.environ.get("PORT", 8000))
    
    # Run application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
