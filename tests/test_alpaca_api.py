"""
Integration tests for Alpaca Paper Trading API.
"""
import os
import json
from unittest.mock import patch, MagicMock

import pytest
from fastapi.testclient import TestClient

# Use absolute imports
from alpaca_integration.main import app
from alpaca_integration.api.routes import router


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
    with patch('alpaca_integration.connectors.alpaca_connector.AlpacaConnector') as mock_connector:
        # Create mock AlpacaConnector
        alpaca_mock = MagicMock()
        
        # Mock account response
        alpaca_mock.get_account.return_value = {
            'id': 'test_account_id',
            'cash': 10000.0,
            'portfolio_value': 15000.0,
            'equity': 15000.0,
            'buying_power': 20000.0,
            'status': 'ACTIVE',
            'trading_blocked': False,
            'transfers_blocked': False,
            'account_blocked': False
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
                'side': 'buy',
                'type': 'market',
                'status': 'new',
                'created_at': '2023-01-01T00:00:00Z',
                'submitted_at': '2023-01-01T00:00:00Z'
            }
        ]
        
        # Mock place order response
        alpaca_mock.place_order.return_value = {
            'id': 'new_order_id',
            'client_order_id': 'new_client_order_id',
            'symbol': 'GOOGL',
            'qty': 3.0,
            'side': 'buy',
            'type': 'market',
            'status': 'new',
            'created_at': '2023-01-01T00:00:00Z',
            'submitted_at': '2023-01-01T00:00:00Z'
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
        
        # Return the mock
        mock_connector.return_value = alpaca_mock
        
        yield alpaca_mock


def test_get_status(client, mock_alpaca):
    """Test GET /api/v1/paper-trading/status endpoint."""
    with patch('alpaca_integration.api.routes.alpaca', mock_alpaca):
        response = client.get("/api/v1/paper-trading/status")
        
        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "account_id" in data
        assert "cash" in data
        assert "portfolio_value" in data


def test_get_account(client, mock_api_key, mock_alpaca):
    """Test GET /api/v1/paper-trading/account endpoint."""
    with patch('alpaca_integration.api.routes.alpaca', mock_alpaca):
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


def test_get_positions(client, mock_api_key, mock_alpaca):
    """Test GET /api/v1/paper-trading/positions endpoint."""
    with patch('alpaca_integration.api.routes.alpaca', mock_alpaca):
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
    with patch('alpaca_integration.api.routes.alpaca', mock_alpaca):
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
    
    with patch('alpaca_integration.api.routes.alpaca', mock_alpaca):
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


if __name__ == "__main__":
    pytest.main(["-v", __file__])
