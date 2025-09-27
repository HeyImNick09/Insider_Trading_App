"""
Broker Status API Endpoints for Insider Trading Application

This module provides FastAPI endpoints to monitor broker status and health.
"""
import logging
import time
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path
from pydantic import BaseModel

# Import broker manager
from enhanced_broker_manager import EnhancedBrokerManager

# Configure logging
logger = logging.getLogger("broker_status_api")

# Create router
router = APIRouter(
    prefix="/broker-status",
    tags=["Broker Status"],
    responses={
        404: {"description": "Broker or resource not found"},
        500: {"description": "Internal server error or broker communication failure"}
    }
)

# Models
class BrokerHealthCheck(BaseModel):
    """Model for broker health check request"""
    broker_name: str

class BrokerHealthResponse(BaseModel):
    """Model for broker health check response"""
    broker_name: str
    healthy: bool
    message: str

class BrokerStatusResponse(BaseModel):
    """Model for broker status response"""
    broker_name: str
    healthy: bool
    type: str
    trading_priority: int
    market_data_priority: int
    last_health_check: float

class AllBrokersStatusResponse(BaseModel):
    """Model for all brokers status response"""
    brokers: Dict[str, BrokerStatusResponse]
    healthy_brokers_count: int
    total_brokers_count: int
    primary_trading_broker: str
    primary_market_data_broker: str

# Dependency to get broker manager
def get_broker_manager():
    """Get broker manager instance"""
    # In a real application, you would get this from a dependency injection system
    # or create a singleton instance
    # Import the main app's broker manager to avoid duplication
    from main import get_broker_manager as main_get_broker_manager
    return main_get_broker_manager()

@router.get(
    "/health",
    response_model=AllBrokersStatusResponse,
    summary="Get health status of all brokers",
    description="Returns the health status of all configured brokers including their connectivity, trading priority, and market data priority",
    responses={
        200: {
            "description": "Successful retrieval of broker health status",
            "content": {
                "application/json": {
                    "example": {
                        "brokers": {
                            "alpaca": {
                                "status": "healthy",
                                "last_check": 1631234567.89,
                                "error": None,
                                "trading_priority": 0,
                                "market_data_priority": 1,
                                "is_default_for_trading": True,
                                "is_default_for_market_data": False
                            },
                            "yfinance": {
                                "status": "healthy",
                                "last_check": 1631234567.89,
                                "error": None,
                                "trading_priority": None,
                                "market_data_priority": 0,
                                "is_default_for_trading": False,
                                "is_default_for_market_data": True
                            }
                        },
                        "healthy_brokers_count": 2,
                        "total_brokers_count": 2,
                        "primary_trading_broker": "alpaca",
                        "primary_market_data_broker": "yfinance"
                    }
                }
            }
        },
        500: {
            "description": "Error retrieving broker health status",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Error getting broker health: Connection timeout"
                    }
                }
            }
        }
    }
)
async def get_all_brokers_health(
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Get health status of all brokers
    
    Returns:
        Health status of all brokers
    """
    try:
        # Get broker status
        status = broker_manager.get_broker_status()
        
        # Count healthy brokers
        healthy_brokers = sum(1 for broker_info in status["brokers"].values() 
                          if broker_info["status"] == "healthy")
        
        # Find primary trading and market data brokers
        primary_trading_broker = "unknown"
        primary_market_data_broker = "unknown"
        
        # Check if there are any brokers in the priority lists
        if status["trading_priority"] and len(status["trading_priority"]) > 0:
            primary_trading_broker = status["trading_priority"][0]
            
        if status["market_data_priority"] and len(status["market_data_priority"]) > 0:
            primary_market_data_broker = status["market_data_priority"][0]
        
        # Format response
        response = {
            "brokers": status["brokers"],
            "healthy_brokers_count": healthy_brokers,
            "total_brokers_count": len(status["brokers"]),
            "primary_trading_broker": primary_trading_broker,
            "primary_market_data_broker": primary_market_data_broker
        }
        
        return response
    except Exception as e:
        logger.error(f"Error getting broker health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting broker health: {str(e)}")

@router.get(
    "/health/{broker_name}",
    response_model=BrokerHealthResponse,
    summary="Check health of a specific broker",
    description="Checks the health of a specific broker by name"
)
async def check_broker_health(
    broker_name: str = Path(..., description="Name of the broker to check"),
    force_check: bool = Query(False, description="Force a new health check"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Check health of a specific broker
    
    Args:
        broker_name: Name of the broker to check
        force_check: Force a new health check
        broker_manager: Broker manager instance
        
    Returns:
        Health status of the broker
    """
    try:
        # Check if broker exists
        if broker_name not in broker_manager.brokers:
            raise HTTPException(status_code=404, detail=f"Broker {broker_name} not found")
        
        # Force health check if requested
        if force_check:
            # Reset last health check time to force a new check
            broker_manager.broker_health[broker_name] = {
                "status": "unknown",
                "last_check": 0,
                "error": None
            }
        
        # Check broker health
        is_healthy = broker_manager.check_broker_health(broker_name)
        
        # Get broker type
        broker_type = broker_manager.brokers[broker_name].__class__.__name__
        
        # Format response
        response = {
            "broker_name": broker_name,
            "healthy": is_healthy,
            "message": f"Broker {broker_name} is {'healthy' if is_healthy else 'unhealthy'}"
        }
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking broker health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error checking broker health: {str(e)}")

@router.post(
    "/failover",
    response_model=Dict[str, Any],
    summary="Trigger broker failover",
    description="Triggers a failover to the next available broker"
)
async def trigger_failover(
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Trigger broker failover
    
    Returns:
        Result of the failover operation
    """
    try:
        # Get current primary brokers
        status = broker_manager.get_broker_status()
        
        old_trading_broker = "unknown"
        old_market_data_broker = "unknown"
        
        min_trading_priority = float('inf')
        min_market_data_priority = float('inf')
        
        for name, broker_status in status.items():
            if broker_status["healthy"]:
                if broker_status["trading_priority"] < min_trading_priority:
                    min_trading_priority = broker_status["trading_priority"]
                    old_trading_broker = name
                    
                if broker_status["market_data_priority"] < min_market_data_priority:
                    min_market_data_priority = broker_status["market_data_priority"]
                    old_market_data_broker = name
        
        # Mark current primary brokers as unhealthy to force failover
        if old_trading_broker in broker_manager.broker_health:
            broker_manager.broker_health[old_trading_broker] = {
                "status": "unhealthy",
                "last_check": time.time(),
                "error": "Manually marked unhealthy for failover"
            }
            
        if old_market_data_broker in broker_manager.broker_health:
            broker_manager.broker_health[old_market_data_broker] = {
                "status": "unhealthy",
                "last_check": time.time(),
                "error": "Manually marked unhealthy for failover"
            }
        
        # Get new primary brokers
        trading_broker_name, _ = broker_manager.get_broker_for_trading()
        market_data_broker_name, _ = broker_manager.get_broker_for_market_data()
        
        # Format response
        response = {
            "old_primary_trading_broker": old_trading_broker,
            "new_primary_trading_broker": trading_broker_name,
            "old_primary_market_data_broker": old_market_data_broker,
            "new_primary_market_data_broker": market_data_broker_name,
            "success": True,
            "message": "Failover triggered successfully"
        }
        
        return response
    except Exception as e:
        logger.error(f"Error triggering failover: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error triggering failover: {str(e)}")

@router.post(
    "/reset-health/{broker_name}",
    response_model=Dict[str, Any],
    summary="Reset health status of a broker",
    description="Resets the health status of a broker to healthy"
)
async def reset_broker_health(
    broker_name: str = Path(..., description="Name of the broker to reset"),
    broker_manager: EnhancedBrokerManager = Depends(get_broker_manager)
):
    """
    Reset broker health status
    
    Args:
        broker_name: Name of the broker to reset
        broker_manager: Broker manager instance
        
    Returns:
        Result of the reset operation
    """
    try:
        # Reset broker health status
        if broker_name:
            # Reset specific broker
            if broker_name in broker_manager.brokers:
                broker_manager.broker_health[broker_name] = {
                    "status": "healthy",
                    "last_check": 0,
                    "error": None
                }
                response = {
                    "broker_name": broker_name,
                    "status": "reset",
                    "message": f"Health status for broker {broker_name} has been reset"
                }
            else:
                raise HTTPException(status_code=404, detail=f"Broker {broker_name} not found")
        else:
            # Reset all brokers
            for name in broker_manager.brokers:
                broker_manager.broker_health[name] = {
                    "status": "healthy",
                    "last_check": 0,
                    "error": None
                }
            response = {
                "status": "reset",
                "message": "Health status for all brokers has been reset"
            }
        # Check current health status after reset
        is_healthy = broker_manager.check_broker_health(broker_name) if broker_name in broker_manager.brokers else True
        
        response = {
            "broker_name": broker_name,
            "health_reset": True,
            "current_health": is_healthy,
            "message": f"Health status of broker {broker_name} has been reset"
        }
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resetting broker health: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error resetting broker health: {str(e)}")
