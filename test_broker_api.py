"""
Integration tests for the broker API endpoints.
"""

import os
import json
import unittest
import sqlite3
from unittest.mock import patch, MagicMock

import requests
from fastapi.testclient import TestClient

from minimal_app import app
from broker_integration import BrokerManager, InsiderTradingSignalGenerator
from trading_strategy import InsiderTradingStrategy, PortfolioManager

# Test client
client = TestClient(app)

# Mock data
MOCK_USER = {
    "email": "test@example.com",
    "password": "password123",
    "full_name": "Test User"
}

MOCK_BROKER_CREDS = {
    "broker_type": "alpaca",
    "api_key": "test_api_key",
    "api_secret": "test_api_secret",
    "paper_trading": True
}

MOCK_ACCOUNT_INFO = {
    "account": {
        "id": "test_account",
        "cash": "10000.00",
        "equity": "15000.00",
        "buying_power": "20000.00",
        "status": "ACTIVE"
    }
}

MOCK_POSITIONS = [
    {
        "symbol": "AAPL",
        "qty": "10",
        "avg_entry_price": "150.00",
        "market_value": "1600.00",
        "unrealized_pl": "100.00",
        "unrealized_pl_percent": "6.67",
        "side": "long"
    }
]

MOCK_ORDERS = [
    {
        "id": "test_order_id",
        "symbol": "AAPL",
        "qty": "10",
        "side": "buy",
        "type": "market",
        "status": "filled",
        "filled_at": "2023-01-01T12:00:00Z",
        "filled_avg_price": "150.00"
    }
]

MOCK_MARKET_DATA = [
    {
        "timestamp": "2023-01-01T12:00:00Z",
        "open": 150.00,
        "high": 155.00,
        "low": 148.00,
        "close": 153.00,
        "volume": 1000000
    }
]

MOCK_INSIDER_SIGNALS = [
    {
        "symbol": "AAPL",
        "signal_type": "BUY",
        "confidence": 0.85,
        "insider_name": "John Doe",
        "insider_title": "Director",
        "transaction_value": 1000000,
        "filing_date": "2023-01-01",
        "source_url": "https://sec.gov/example"
    }
]

MOCK_RISK_PROFILE = {
    "id": 1,
    "user_id": 1,
    "name": "Conservative",
    "max_position_size": 0.05,
    "stop_loss_percent": 0.05,
    "take_profit_percent": 0.15,
    "max_sector_exposure": 0.20,
    "circuit_breaker_threshold": 0.10,
    "volatility_adjustment": 0.8,
    "market_condition": "neutral",
    "is_active": True
}

class TestBrokerAPI(unittest.TestCase):
    """Test cases for broker API endpoints"""
    
    def setUp(self):
        """Set up test environment"""
        # Create test database
        self.db_path = ":memory:"
        os.environ["SQLITE_DB_PATH"] = self.db_path
        
        # Create test tables
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            full_name TEXT,
            is_active BOOLEAN NOT NULL DEFAULT 1,
            is_superuser BOOLEAN NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Create risk_profiles table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS risk_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            max_position_size REAL NOT NULL DEFAULT 0.05,
            stop_loss_percent REAL NOT NULL DEFAULT 0.05,
            take_profit_percent REAL NOT NULL DEFAULT 0.15,
            max_sector_exposure REAL NOT NULL DEFAULT 0.20,
            circuit_breaker_threshold REAL NOT NULL DEFAULT 0.10,
            volatility_adjustment REAL NOT NULL DEFAULT 1.0,
            market_condition TEXT NOT NULL DEFAULT 'neutral',
            is_active BOOLEAN NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')
        
        # Create insider_filings table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS insider_filings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            company_name TEXT NOT NULL,
            insider_name TEXT NOT NULL,
            insider_title TEXT,
            transaction_type TEXT NOT NULL,
            transaction_date TEXT NOT NULL,
            transaction_value REAL,
            shares_traded INTEGER,
            shares_owned INTEGER,
            filing_date TEXT NOT NULL,
            source_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Insert test user
        cursor.execute('''
        INSERT INTO users (email, hashed_password, full_name)
        VALUES (?, ?, ?)
        ''', (MOCK_USER["email"], "$2b$12$test_hash", MOCK_USER["full_name"]))
        
        # Insert test risk profile
        cursor.execute('''
        INSERT INTO risk_profiles (
            user_id, name, max_position_size, stop_loss_percent, take_profit_percent,
            max_sector_exposure, circuit_breaker_threshold, volatility_adjustment,
            market_condition, is_active
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            1, MOCK_RISK_PROFILE["name"], MOCK_RISK_PROFILE["max_position_size"],
            MOCK_RISK_PROFILE["stop_loss_percent"], MOCK_RISK_PROFILE["take_profit_percent"],
            MOCK_RISK_PROFILE["max_sector_exposure"], MOCK_RISK_PROFILE["circuit_breaker_threshold"],
            MOCK_RISK_PROFILE["volatility_adjustment"], MOCK_RISK_PROFILE["market_condition"],
            MOCK_RISK_PROFILE["is_active"]
        ))
        
        # Insert test insider filing
        cursor.execute('''
        INSERT INTO insider_filings (
            ticker, company_name, insider_name, insider_title, transaction_type,
            transaction_date, transaction_value, shares_traded, shares_owned,
            filing_date, source_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            "AAPL", "Apple Inc.", "John Doe", "Director", "P",
            "2023-01-01", 1000000, 5000, 10000, "2023-01-01", "https://sec.gov/example"
        ))
        
        conn.commit()
        conn.close()
        
        # Get authentication token
        response = client.post(
            "/token",
            data={"username": MOCK_USER["email"], "password": MOCK_USER["password"]}
        )
        self.token = response.json().get("access_token", "")
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @patch("broker_integration.BrokerManager")
    def test_connect_broker(self, mock_broker_manager):
        """Test connecting to a broker"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.connect_broker.return_value = {"status": "connected", "broker_id": "test_broker"}
        
        # Test endpoint
        response = client.post(
            "/api/broker/connect",
            json=MOCK_BROKER_CREDS,
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "connected")
        mock_instance.connect_broker.assert_called_once_with(
            MOCK_BROKER_CREDS["broker_type"],
            MOCK_BROKER_CREDS["api_key"],
            MOCK_BROKER_CREDS["api_secret"],
            MOCK_BROKER_CREDS["paper_trading"]
        )
    
    @patch("broker_integration.BrokerManager")
    def test_list_brokers(self, mock_broker_manager):
        """Test listing connected brokers"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.list_brokers.return_value = [
            {"broker_id": "test_broker", "broker_type": "alpaca", "connected": True}
        ]
        
        # Test endpoint
        response = client.get("/api/broker/list", headers=self.headers)
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["broker_id"], "test_broker")
        mock_instance.list_brokers.assert_called_once()
    
    @patch("broker_integration.BrokerManager")
    def test_get_account_info(self, mock_broker_manager):
        """Test getting account info"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.get_account_info.return_value = MOCK_ACCOUNT_INFO
        
        # Test endpoint
        response = client.get(
            "/api/broker/account?broker_name=alpaca",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["account"]["id"], "test_account")
        mock_instance.get_account_info.assert_called_once_with("alpaca")
    
    @patch("broker_integration.BrokerManager")
    def test_get_positions(self, mock_broker_manager):
        """Test getting positions"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.get_positions.return_value = MOCK_POSITIONS
        
        # Test endpoint
        response = client.get(
            "/api/broker/positions?broker_name=alpaca",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["symbol"], "AAPL")
        mock_instance.get_positions.assert_called_once_with("alpaca")
    
    @patch("broker_integration.BrokerManager")
    def test_get_orders(self, mock_broker_manager):
        """Test getting orders"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.get_orders.return_value = MOCK_ORDERS
        
        # Test endpoint
        response = client.get(
            "/api/broker/orders?broker_name=alpaca",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["symbol"], "AAPL")
        mock_instance.get_orders.assert_called_once_with("alpaca")
    
    @patch("broker_integration.BrokerManager")
    def test_place_order(self, mock_broker_manager):
        """Test placing an order"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.place_order.return_value = {"orderId": "test_order_id", "status": "filled"}
        
        # Test endpoint
        order_data = {
            "symbol": "AAPL",
            "quantity": 10,
            "side": "buy",
            "order_type": "market",
            "time_in_force": "day",
            "broker_name": "alpaca"
        }
        response = client.post(
            "/api/broker/order",
            json=order_data,
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["orderId"], "test_order_id")
        mock_instance.place_order.assert_called_once_with(
            symbol="AAPL",
            quantity=10,
            side="buy",
            order_type="market",
            broker_name="alpaca",
            time_in_force="day",
            limit_price=None,
            stop_price=None
        )
    
    @patch("broker_integration.BrokerManager")
    def test_cancel_order(self, mock_broker_manager):
        """Test canceling an order"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.cancel_order.return_value = {"status": "canceled"}
        
        # Test endpoint
        response = client.delete(
            "/api/broker/order/test_order_id?broker_name=alpaca",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "canceled")
        mock_instance.cancel_order.assert_called_once_with("test_order_id", "alpaca")
    
    @patch("broker_integration.BrokerManager")
    def test_get_market_data(self, mock_broker_manager):
        """Test getting market data"""
        # Mock broker manager
        mock_instance = MagicMock()
        mock_broker_manager.return_value = mock_instance
        mock_instance.get_market_data.return_value = MOCK_MARKET_DATA
        
        # Test endpoint
        response = client.get(
            "/api/broker/market-data/AAPL?timeframe=1D&limit=1&broker_name=alpaca",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["close"], 153.00)
        mock_instance.get_market_data.assert_called_once_with(
            symbol="AAPL",
            timeframe="1D",
            limit=1,
            broker_name="alpaca"
        )
    
    @patch("broker_integration.InsiderTradingSignalGenerator")
    def test_generate_signals(self, mock_signal_generator):
        """Test generating insider trading signals"""
        # Mock signal generator
        mock_instance = MagicMock()
        mock_signal_generator.return_value = mock_instance
        mock_instance.generate_signals.return_value = MOCK_INSIDER_SIGNALS
        
        # Test endpoint
        response = client.get(
            "/api/broker/signals?risk_profile_id=1",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["symbol"], "AAPL")
        mock_instance.generate_signals.assert_called_once()
    
    @patch("trading_strategy.InsiderTradingStrategy")
    @patch("broker_integration.BrokerManager")
    def test_execute_signals(self, mock_broker_manager, mock_strategy):
        """Test executing insider trading signals"""
        # Mock broker manager and strategy
        mock_broker = MagicMock()
        mock_broker_manager.return_value = mock_broker
        
        mock_strat = MagicMock()
        mock_strategy.return_value = mock_strat
        mock_strat.execute.return_value = {
            "status": "success",
            "trades_executed": 1,
            "trades": [{"symbol": "AAPL", "side": "buy", "quantity": 10}]
        }
        
        # Test endpoint
        response = client.post(
            "/api/broker/execute-signals",
            json={"risk_profile_id": 1, "broker_name": "alpaca"},
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")
        self.assertEqual(response.json()["trades_executed"], 1)
        mock_strat.execute.assert_called_once()
    
    @patch("trading_strategy.PortfolioManager")
    @patch("broker_integration.BrokerManager")
    def test_portfolio_summary(self, mock_broker_manager, mock_portfolio_manager):
        """Test getting portfolio summary"""
        # Mock broker manager and portfolio manager
        mock_broker = MagicMock()
        mock_broker_manager.return_value = mock_broker
        
        mock_portfolio = MagicMock()
        mock_portfolio_manager.return_value = mock_portfolio
        mock_portfolio.get_portfolio_summary.return_value = {
            "total_equity": 15000.00,
            "cash": 5000.00,
            "total_market_value": 10000.00,
            "position_count": 1
        }
        
        # Test endpoint
        response = client.get(
            "/api/broker/portfolio?broker_name=alpaca",
            headers=self.headers
        )
        
        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_equity"], 15000.00)
        self.assertEqual(response.json()["position_count"], 1)
        mock_portfolio.get_portfolio_summary.assert_called_once_with("alpaca")
    
    def tearDown(self):
        """Clean up after tests"""
        # Reset environment variables
        if "SQLITE_DB_PATH" in os.environ:
            del os.environ["SQLITE_DB_PATH"]


if __name__ == "__main__":
    unittest.main()
