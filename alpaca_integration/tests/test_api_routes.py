"""
Integration tests for API routes.
"""
import os
import json
from unittest.mock import patch, MagicMock

import pytest
from fastapi.testclient import TestClient

from ..main import app
from ..api.routes import alpaca, evaluator, executor, tracker


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_api_key():
    """Mock API key for authentication."""
    return "test_api_key"


@pytest.fixture
def mock_alpaca():
    """Mock AlpacaConnector for testing."""
    with patch('alpaca_trade_api.REST') as mock_rest:
        # Create mock AlpacaConnector
        alpaca_mock = MagicMock()
        
        # Mock account response
        alpaca_mock.get_account.return_value = {
            'id': 'test_account_id',
            'cash': 10000.0,
            'portfolio_value': 15000.0,
            'equity': 15000.0,
            'buying_power': 20000.0,
            'initial_margin': 0.0,
            'maintenance_margin': 0.0,
            'status': 'ACTIVE',
            'trading_blocked': False,
            'transfers_blocked': False,
            'account_blocked': False,
            'created_at': '2023-01-01T00:00:00Z',
            'shorting_enabled': True,
            'long_market_value': 5000.0,
            'short_market_value': 0.0,
            'equity_change_today': 500.0,
            'equity_change_pct': 0.0344827586
        }
        
        # Mock positions response
        alpaca_mock.get_positions.return_value = [
            {
                'symbol': 'AAPL',
                'qty': 10.0,
                'avg_entry_price': 150.0,
                'market_value': 1600.0,
                'cost_basis': 1500.0,
                'unrealized_pl': 100.0,
                'unrealized_plpc': 0.0666,
                'current_price': 160.0,
                'lastday_price': 155.0,
                'change_today': 0.0322,
                'side': 'long'
            }
        ]
        
        # Mock orders response
        alpaca_mock.get_orders.return_value = [
            {
                'id': 'test_order_id',
                'client_order_id': 'test_client_order_id',
                'symbol': 'MSFT',
                'qty': 5.0,
                'filled_qty': 0.0,
                'side': 'buy',
                'type': 'market',
                'status': 'new',
                'created_at': '2023-01-01T00:00:00Z',
                'updated_at': None,
                'submitted_at': '2023-01-01T00:00:00Z',
                'filled_at': None,
                'limit_price': None,
                'stop_price': None,
                'filled_avg_price': None
            }
        ]
        
        # Mock place order response
        alpaca_mock.place_order.return_value = {
            'id': 'new_order_id',
            'client_order_id': 'new_client_order_id',
            'symbol': 'GOOGL',
            'qty': 3.0,
            'filled_qty': 0.0,
            'side': 'buy',
            'type': 'market',
            'status': 'new',
            'created_at': '2023-01-01T00:00:00Z',
            'updated_at': None,
            'submitted_at': '2023-01-01T00:00:00Z',
            'filled_at': None,
            'limit_price': None,
            'stop_price': None,
            'filled_avg_price': None
        }
        
        # Mock cancel order response
        alpaca_mock.cancel_order.return_value = True
        
        # Mock clock response
        alpaca_mock.get_clock.return_value = {
            'is_open': True,
            'next_open': '2023-01-02T09:30:00Z',
            'next_close': '2023-01-01T16:00:00Z',
            'timestamp': '2023-01-01T12:00:00Z'
        }
        
        # Replace the global alpaca instance with our mock
        global alpaca
        alpaca = alpaca_mock
        
        yield alpaca_mock


@pytest.fixture
def mock_executor():
    """Mock TradeExecutor for testing."""
    # Create mock TradeExecutor
    executor_mock = MagicMock()
    
    # Mock status response
    executor_mock.get_status.return_value = {
        'running': False,
        'circuit_breaker_triggered': False,
        'last_check_time': '2023-01-01T12:00:00Z',
        'daily_starting_value': 15000.0,
        'processed_signals_count': 5,
        'max_positions': 10,
        'max_position_size': 0.1,
        'circuit_breaker_daily_loss': 0.03,
        'circuit_breaker_max_drawdown': 0.15
    }
    
    # Replace the global executor instance with our mock
    global executor
    executor = executor_mock
    
    yield executor_mock


@pytest.fixture
def mock_tracker():
    """Mock PerformanceTracker for testing."""
    # Create mock PerformanceTracker
    tracker_mock = MagicMock()
    
    # Mock portfolio performance response
    tracker_mock.get_portfolio_performance.return_value = {
        'total_return': 10.5,
        'daily_return': 0.75,
        'annualized_return': 25.0,
        'volatility': 12.0,
        'sharpe_ratio': 1.8,
        'sortino_ratio': 2.2,
        'max_drawdown': 5.0,
        'win_rate': 65.0,
        'profit_factor': 2.5,
        'avg_profit': 3.2,
        'avg_loss': -1.5,
        'avg_profit_loss_ratio': 2.13,
        'equity': [14000.0, 14500.0, 15000.0],
        'timestamps': [1672531200, 1672617600, 1672704000]
    }
    
    # Replace the global tracker instance with our mock
    global tracker
    tracker = tracker_mock
    
    yield tracker_mock


def test_get_status(client, mock_api_key, mock_alpaca):
    """Test GET /api/v1/paper-trading/status endpoint."""
    response = client.get("/api/v1/paper-trading/status")
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "connected"
    assert data["account_id"] == "test_account_id"
    assert data["cash"] == 10000.0
    assert data["portfolio_value"] == 15000.0
    assert data["trading_enabled"] == True


def test_get_account(client, mock_api_key, mock_alpaca):
    """Test GET /api/v1/paper-trading/account endpoint."""
    response = client.get(
        "/api/v1/paper-trading/account",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "test_account_id"
    assert data["cash"] == 10000.0
    assert data["portfolio_value"] == 15000.0
    assert data["equity"] == 15000.0
    assert data["buying_power"] == 20000.0
    assert data["status"] == "ACTIVE"


def test_get_account_unauthorized(client, mock_alpaca):
    """Test GET /api/v1/paper-trading/account endpoint without API key."""
    response = client.get("/api/v1/paper-trading/account")
    
    # Verify response
    assert response.status_code == 401
    data = response.json()
    assert "detail" in data
    assert "API key is missing" in data["detail"]


def test_get_positions(client, mock_api_key, mock_alpaca):
    """Test GET /api/v1/paper-trading/positions endpoint."""
    response = client.get(
        "/api/v1/paper-trading/positions",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["symbol"] == "AAPL"
    assert data[0]["qty"] == 10.0
    assert data[0]["avg_entry_price"] == 150.0
    assert data[0]["market_value"] == 1600.0
    assert data[0]["unrealized_pl"] == 100.0
    assert data[0]["side"] == "long"


def test_get_orders(client, mock_api_key, mock_alpaca):
    """Test GET /api/v1/paper-trading/orders endpoint."""
    response = client.get(
        "/api/v1/paper-trading/orders",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == "test_order_id"
    assert data[0]["symbol"] == "MSFT"
    assert data[0]["qty"] == 5.0
    assert data[0]["side"] == "buy"
    assert data[0]["type"] == "market"
    assert data[0]["status"] == "new"


def test_place_order(client, mock_api_key, mock_alpaca):
    """Test POST /api/v1/paper-trading/orders endpoint."""
    # Create order request
    order_request = {
        "symbol": "GOOGL",
        "qty": 3,
        "side": "buy",
        "order_type": "market",
        "time_in_force": "day"
    }
    
    response = client.post(
        "/api/v1/paper-trading/orders",
        headers={"X-API-Key": mock_api_key},
        json=order_request
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "new_order_id"
    assert data["symbol"] == "GOOGL"
    assert data["qty"] == 3.0
    assert data["side"] == "buy"
    assert data["type"] == "market"
    assert data["status"] == "new"
    
    # Verify API call
    mock_alpaca.place_order.assert_called_once_with(
        symbol="GOOGL",
        qty=3,
        side="buy",
        type="market",
        time_in_force="day",
        limit_price=None,
        stop_price=None,
        client_order_id=None,
        extended_hours=False
    )


def test_place_order_validation_error(client, mock_api_key, mock_alpaca):
    """Test POST /api/v1/paper-trading/orders endpoint with validation error."""
    # Create invalid order request (missing required field)
    order_request = {
        "symbol": "GOOGL",
        # Missing qty
        "side": "buy",
        "order_type": "market",
        "time_in_force": "day"
    }
    
    response = client.post(
        "/api/v1/paper-trading/orders",
        headers={"X-API-Key": mock_api_key},
        json=order_request
    )
    
    # Verify response
    assert response.status_code == 422  # Validation error
    data = response.json()
    assert "detail" in data


def test_cancel_order(client, mock_api_key, mock_alpaca):
    """Test DELETE /api/v1/paper-trading/orders/{order_id} endpoint."""
    response = client.delete(
        "/api/v1/paper-trading/orders/test_order_id",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    
    # Verify API call
    mock_alpaca.cancel_order.assert_called_once_with("test_order_id")


def test_get_performance(client, mock_api_key, mock_tracker):
    """Test GET /api/v1/paper-trading/performance endpoint."""
    response = client.get(
        "/api/v1/paper-trading/performance",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["total_return"] == 10.5
    assert data["daily_return"] == 0.75
    assert data["sharpe_ratio"] == 1.8
    assert data["max_drawdown"] == 5.0
    assert data["win_rate"] == 65.0
    assert len(data["equity"]) == 3
    assert len(data["timestamps"]) == 3


def test_get_auto_trading_status(client, mock_api_key, mock_executor):
    """Test GET /api/v1/paper-trading/auto-trading/status endpoint."""
    response = client.get(
        "/api/v1/paper-trading/auto-trading/status",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "stopped"  # Based on running=False in mock
    assert data["running"] == False
    assert data["circuit_breaker_triggered"] == False
    assert data["last_check_time"] == "2023-01-01T12:00:00Z"
    assert data["daily_starting_value"] == 15000.0
    assert data["processed_signals_count"] == 5
    assert data["max_positions"] == 10
    assert data["max_position_size"] == 0.1


def test_start_auto_trading(client, mock_api_key, mock_executor):
    """Test POST /api/v1/paper-trading/auto-trading/start endpoint."""
    response = client.post(
        "/api/v1/paper-trading/auto-trading/start",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "started"
    
    # Verify executor method called
    mock_executor.start.assert_called_once()


def test_stop_auto_trading(client, mock_api_key, mock_executor):
    """Test POST /api/v1/paper-trading/auto-trading/stop endpoint."""
    response = client.post(
        "/api/v1/paper-trading/auto-trading/stop",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "stopped"
    
    # Verify executor method called
    mock_executor.stop.assert_called_once()


def test_reset_circuit_breaker(client, mock_api_key, mock_executor):
    """Test POST /api/v1/paper-trading/auto-trading/reset-circuit-breaker endpoint."""
    response = client.post(
        "/api/v1/paper-trading/auto-trading/reset-circuit-breaker",
        headers={"X-API-Key": mock_api_key}
    )
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "reset"
    
    # Verify executor method called
    mock_executor.reset_circuit_breaker.assert_called_once()


def test_process_signal(client, mock_api_key, mock_alpaca, mock_executor):
    """Test POST /api/v1/paper-trading/signals endpoint."""
    # Create signal request
    signal_request = {
        "id": "test_signal_id",
        "symbol": "NVDA",
        "company_name": "NVIDIA Corporation",
        "signal_type": "Insider Buy",
        "direction": "buy",
        "confidence": 0.85,
        "generated_at": "2023-01-01T10:00:00Z",
        "source": "SEC Form 4",
        "description": "CFO purchased 5,000 shares"
    }
    
    # Mock evaluator filter_signals to return the signal
    with patch('..utils.signal_evaluator.SignalEvaluator.filter_signals', return_value=[signal_request]):
        # Mock get_latest_quote
        mock_alpaca.get_latest_quote.return_value = {"ask_price": 200.0}
        
        # Mock place_order_with_risk_management
        mock_alpaca.place_order_with_risk_management.return_value = {
            "primary_order": {"id": "signal_order_id"},
            "risk_parameters": {}
        }
        
        response = client.post(
            "/api/v1/paper-trading/signals",
            headers={"X-API-Key": mock_api_key},
            json=signal_request
        )
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "test_signal_id"
        assert data["symbol"] == "NVDA"
        assert data["status"] == "executed"
        assert "signal_order_id" in data["message"]


if __name__ == "__main__":
    pytest.main()
