"""
Main application for Alpaca paper trading integration.
"""
import os
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

import uvicorn
from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine
from dotenv import load_dotenv

from .api.routes import router as api_router
from .models.database import init_db, get_engine
from .connectors.alpaca_connector import AlpacaConnector
from .utils.signal_evaluator import SignalEvaluator
from .utils.trade_executor import TradeExecutor
from .utils.performance_tracker import PerformanceTracker
from .config import settings

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('alpaca_integration.log')
    ]
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Insider Trading App - Alpaca Paper Trading Integration",
    description="API for integrating insider trading signals with Alpaca paper trading",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
db_url = os.environ.get('DATABASE_URL', 'sqlite:///alpaca_trading.db')
engine = get_engine(db_url)
init_db(engine)

# Create instances
alpaca = AlpacaConnector(paper_trading=True)
evaluator = SignalEvaluator()
executor = TradeExecutor(alpaca, evaluator)
tracker = PerformanceTracker(alpaca)

# Include API router
app.include_router(api_router)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def root(request: Request):
    """Root endpoint that redirects to dashboard"""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Alpaca Paper Trading Dashboard"}
    )


@app.get("/dashboard")
async def dashboard(request: Request):
    """Dashboard page"""
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "title": "Alpaca Paper Trading Dashboard"}
    )


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Starting Alpaca paper trading integration")
    
    # Check Alpaca connection
    try:
        account = alpaca.get_account()
        logger.info(f"Connected to Alpaca account: {account['id']}")
    except Exception as e:
        logger.error(f"Error connecting to Alpaca: {e}")
    
    # Start auto trading if enabled
    if os.environ.get('AUTO_TRADING_ENABLED', 'False').lower() == 'true':
        executor.start()
        logger.info("Auto trading started")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Shutting down Alpaca paper trading integration")
    
    # Stop auto trading
    if executor.running:
        executor.stop()
        logger.info("Auto trading stopped")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )


def start():
    """Start the application"""
    uvicorn.run(
        "alpaca_integration.main:app",
        host=os.environ.get('HOST', '0.0.0.0'),
        port=int(os.environ.get('PORT', 8000)),
        reload=os.environ.get('DEBUG', 'False').lower() == 'true'
    )


if __name__ == "__main__":
    start()
