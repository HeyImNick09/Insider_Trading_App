"""
Integration tests for risk management API endpoints
"""
import pytest
from httpx import AsyncClient
from fastapi import status

from app.core.config import settings
from app.models.broker import OrderSide, OrderType, TimeInForce
from app.schemas.risk_management import MarketCondition


@pytest.mark.asyncio
async def test_calculate_position_size(
    client: AsyncClient, superuser_token_headers: dict, test_db, test_trading_account
):
    """Test position size calculation endpoint"""
    # Create test data
    account_id = test_trading_account["id"]
    ticker = "AAPL"
    
    # Test request
    response = await client.post(
        f"{settings.API_V1_STR}/risk-management/position-size",
        headers=superuser_token_headers,
        json={
            "account_id": account_id,
            "ticker": ticker,
            "prediction_confidence": 0.85,
            "prediction_change_pct": 2.5,
            "max_position_size": 0.05
        },
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["success"] is True
    assert data["account_id"] == account_id
    assert data["ticker"] == ticker
    assert "position_size_pct" in data
    assert "max_shares" in data
    assert "max_value" in data
    assert data["position_size_pct"] > 0
    assert data["max_shares"] >= 0
    assert data["max_value"] > 0


@pytest.mark.asyncio
async def test_calculate_stop_loss(client: AsyncClient, superuser_token_headers: dict):
    """Test stop loss calculation endpoint"""
    # Test request
    response = await client.post(
        f"{settings.API_V1_STR}/risk-management/stop-loss",
        headers=superuser_token_headers,
        json={
            "entry_price": 150.75,
            "prediction_confidence": 0.85,
            "custom_stop_loss_pct": 0.03
        },
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "entry_price" in data
    assert "stop_loss_price" in data
    assert "stop_loss_pct" in data
    assert data["entry_price"] == 150.75
    assert data["stop_loss_price"] < data["entry_price"]
    assert data["stop_loss_pct"] > 0


@pytest.mark.asyncio
async def test_calculate_take_profit(client: AsyncClient, superuser_token_headers: dict):
    """Test take profit calculation endpoint"""
    # Test request
    response = await client.post(
        f"{settings.API_V1_STR}/risk-management/take-profit",
        headers=superuser_token_headers,
        json={
            "entry_price": 150.75,
            "prediction_confidence": 0.85,
            "predicted_change_pct": 2.5,
            "custom_take_profit_pct": 0.05
        },
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "entry_price" in data
    assert "take_profit_price" in data
    assert "take_profit_pct" in data
    assert data["entry_price"] == 150.75
    assert data["take_profit_price"] > data["entry_price"]
    assert data["take_profit_pct"] > 0


@pytest.mark.asyncio
async def test_check_circuit_breaker(
    client: AsyncClient, superuser_token_headers: dict, test_db, test_trading_account
):
    """Test circuit breaker check endpoint"""
    # Create test data
    account_id = test_trading_account["id"]
    
    # Test request
    response = await client.get(
        f"{settings.API_V1_STR}/risk-management/circuit-breaker/{account_id}?lookback_days=1",
        headers=superuser_token_headers,
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "circuit_breaker_triggered" in data
    assert isinstance(data["circuit_breaker_triggered"], bool)
    assert "account_id" in data
    assert data["account_id"] == account_id


@pytest.mark.asyncio
async def test_generate_trade_plan(
    client: AsyncClient, superuser_token_headers: dict, test_db, test_trading_account, test_insider_trade
):
    """Test trade plan generation endpoint"""
    # Create test data
    account_id = test_trading_account["id"]
    ticker = "AAPL"
    trade_id = test_insider_trade["id"]
    
    # Test request
    response = await client.post(
        f"{settings.API_V1_STR}/risk-management/trade-plan",
        headers=superuser_token_headers,
        json={
            "account_id": account_id,
            "ticker": ticker,
            "trade_id": trade_id,
            "custom_params": {
                "max_position_size": 0.05,
                "stop_loss_pct": 0.03,
                "take_profit_pct": 0.05,
                "confidence_threshold": 0.7
            }
        },
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["success"] is True
    assert data["account_id"] == account_id
    assert data["ticker"] == ticker
    assert "prediction" in data
    assert "order" in data
    assert "risk_management" in data
    assert "recommendation" in data
    
    # Verify order details
    assert "side" in data["order"]
    assert data["order"]["side"] in [OrderSide.BUY.value, OrderSide.SELL.value]
    assert "quantity" in data["order"]
    assert data["order"]["quantity"] >= 0
    
    # Verify risk management details
    assert "entry_price" in data["risk_management"]
    assert "stop_loss_price" in data["risk_management"]
    assert "take_profit_price" in data["risk_management"]
    assert "risk_reward_ratio" in data["risk_management"]
    assert data["risk_management"]["risk_reward_ratio"] >= 0


@pytest.mark.asyncio
async def test_adjust_for_market_conditions(
    client: AsyncClient, superuser_token_headers: dict, test_db, test_trading_account
):
    """Test market condition adjustment endpoint"""
    # Create test data
    account_id = test_trading_account["id"]
    ticker = "AAPL"
    
    # Create a sample trade plan
    trade_plan = {
        "success": True,
        "account_id": account_id,
        "ticker": ticker,
        "prediction": {
            "direction": "up",
            "confidence": 0.85,
            "predicted_change_pct": 2.5
        },
        "order": {
            "side": OrderSide.BUY.value,
            "quantity": 10,
            "max_value": 1500.0,
            "type": OrderType.LIMIT.value,
            "time_in_force": TimeInForce.DAY.value
        },
        "risk_management": {
            "entry_price": 150.75,
            "stop_loss_price": 146.23,
            "take_profit_price": 158.29,
            "stop_loss_pct": 0.03,
            "take_profit_pct": 0.05,
            "position_size_pct": 0.05,
            "risk_reward_ratio": 1.67
        },
        "recommendation": "Trade meets risk management criteria"
    }
    
    # Test request for bullish market
    response = await client.post(
        f"{settings.API_V1_STR}/risk-management/adjust-for-market",
        headers=superuser_token_headers,
        json={
            "trade_plan": trade_plan,
            "market_condition": MarketCondition.BULLISH.value
        },
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["success"] is True
    assert data["account_id"] == account_id
    assert data["ticker"] == ticker
    assert "market_condition" in data
    assert data["market_condition"] == MarketCondition.BULLISH.value
    
    # Test request for bearish market
    response = await client.post(
        f"{settings.API_V1_STR}/risk-management/adjust-for-market",
        headers=superuser_token_headers,
        json={
            "trade_plan": trade_plan,
            "market_condition": MarketCondition.BEARISH.value
        },
    )
    
    # Verify response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "market_condition" in data
    assert data["market_condition"] == MarketCondition.BEARISH.value
    
    # Compare bullish and bearish adjustments (they should be different)
    assert data["risk_management"]["position_size_pct"] != trade_plan["risk_management"]["position_size_pct"]
