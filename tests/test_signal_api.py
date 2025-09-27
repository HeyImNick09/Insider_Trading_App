"""
Integration tests for Signal Filtering API.
"""
import os
import json
from unittest.mock import patch, MagicMock

import pytest
from fastapi.testclient import TestClient

# Import the main application
from signal_filtering_api import router as signal_router
from main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_user():
    """Mock authenticated user for testing."""
    return MagicMock(id=1, username="test_user", is_active=True)


@pytest.fixture
def mock_signals():
    """Mock signals data for testing."""
    return [
        {
            "date": "2025-09-03",
            "symbol": "AMZN",
            "signal_type": "Insider Buy",
            "direction": "BUY",
            "confidence": 0.89,
            "result": "Profitable",
            "pnl": 0.042,
            "sector": "Technology",
            "price": 178.25,
            "stop_loss": 170.50,
            "take_profit": 190.00,
            "risk_reward_ratio": 1.5,
            "position_size": 5000.00,
            "trade_recommended": True
        },
        {
            "date": "2025-09-02",
            "symbol": "META",
            "signal_type": "Earnings Beat",
            "direction": "BUY",
            "confidence": 0.75,
            "result": "Profitable",
            "pnl": 0.028,
            "sector": "Technology",
            "price": 425.75,
            "stop_loss": 410.00,
            "take_profit": 450.00,
            "risk_reward_ratio": 1.5,
            "position_size": 4000.00,
            "trade_recommended": True
        },
        {
            "date": "2025-09-01",
            "symbol": "NFLX",
            "signal_type": "Analyst Downgrade",
            "direction": "SELL",
            "confidence": 0.65,
            "result": "Loss",
            "pnl": -0.015,
            "sector": "Entertainment",
            "price": 650.00,
            "stop_loss": 670.00,
            "take_profit": 620.00,
            "risk_reward_ratio": 1.5,
            "position_size": 3000.00,
            "trade_recommended": True
        }
    ]


def test_get_signals(client, mock_user, mock_signals):
    """Test GET /api/v1/signals/ endpoint."""
    with patch('signal_filtering_api.get_current_active_user', return_value=mock_user):
        with patch('signal_filtering_api._signals_db', mock_signals):
            response = client.get("/api/v1/signals/")
            
            # Verify response
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert data[0]["symbol"] == "AMZN"
            assert data[0]["signal_type"] == "Insider Buy"
            assert data[0]["confidence"] == 0.89


def test_filter_signals(client, mock_user, mock_signals):
    """Test POST /api/v1/signals/filter endpoint."""
    with patch('signal_filtering_api.get_current_active_user', return_value=mock_user):
        with patch('signal_filtering_api._signals_db', mock_signals):
            # Create filter request
            filter_request = {
                "min_confidence": 0.7,
                "profitable_only": True,
                "types": ["Insider Buy", "Earnings Beat"]
            }
            
            response = client.post(
                "/api/v1/signals/filter",
                json=filter_request
            )
            
            # Verify response
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["symbol"] == "AMZN"
            assert data[1]["symbol"] == "META"


def test_get_signal_types(client, mock_user, mock_signals):
    """Test GET /api/v1/signals/types endpoint."""
    with patch('signal_filtering_api.get_current_active_user', return_value=mock_user):
        with patch('signal_filtering_api._signals_db', mock_signals):
            response = client.get("/api/v1/signals/types")
            
            # Verify response
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert "Insider Buy" in data
            assert "Earnings Beat" in data
            assert "Analyst Downgrade" in data


def test_get_sectors(client, mock_user, mock_signals):
    """Test GET /api/v1/signals/sectors endpoint."""
    with patch('signal_filtering_api.get_current_active_user', return_value=mock_user):
        with patch('signal_filtering_api._signals_db', mock_signals):
            response = client.get("/api/v1/signals/sectors")
            
            # Verify response
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert "Technology" in data
            assert "Entertainment" in data


def test_get_symbols(client, mock_user, mock_signals):
    """Test GET /api/v1/signals/symbols endpoint."""
    with patch('signal_filtering_api.get_current_active_user', return_value=mock_user):
        with patch('signal_filtering_api._signals_db', mock_signals):
            response = client.get("/api/v1/signals/symbols")
            
            # Verify response
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert "AMZN" in data
            assert "META" in data
            assert "NFLX" in data


def test_get_performance_metrics(client, mock_user, mock_signals):
    """Test GET /api/v1/signals/performance endpoint."""
    with patch('signal_filtering_api.get_current_active_user', return_value=mock_user):
        with patch('signal_filtering_api._signals_db', mock_signals):
            response = client.get("/api/v1/signals/performance")
            
            # Verify response
            assert response.status_code == 200
            data = response.json()
            assert "total_signals" in data
            assert data["total_signals"] == 3
            assert "profitable_signals" in data
            assert data["profitable_signals"] == 2
            assert "losing_signals" in data
            assert data["losing_signals"] == 1
            assert "win_rate" in data
            assert data["win_rate"] == pytest.approx(2/3)
            assert "performance_by_type" in data
            assert len(data["performance_by_type"]) == 3


if __name__ == "__main__":
    pytest.main(["-v", __file__])
