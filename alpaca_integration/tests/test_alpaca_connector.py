"""
Unit tests for AlpacaConnector class.
"""
import os
import unittest
from unittest.mock import patch, MagicMock

import pytest
from alpaca_trade_api.rest import APIError

from ..connectors.alpaca_connector import AlpacaConnector


class TestAlpacaConnector(unittest.TestCase):
    """Test cases for AlpacaConnector class."""
    
    def setUp(self):
        """Set up test environment."""
        # Mock environment variables
        self.env_patcher = patch.dict(os.environ, {
            'ALPACA_API_KEY': 'test_api_key',
            'ALPACA_API_SECRET': 'test_api_secret'
        })
        self.env_patcher.start()
        
        # Create AlpacaConnector instance with mocked API
        self.api_mock = MagicMock()
        with patch('alpaca_trade_api.REST', return_value=self.api_mock):
            self.connector = AlpacaConnector(paper_trading=True)
    
    def tearDown(self):
        """Clean up after tests."""
        self.env_patcher.stop()
    
    def test_initialization(self):
        """Test AlpacaConnector initialization."""
        # Test with default environment variables
        with patch('alpaca_trade_api.REST') as mock_rest:
            connector = AlpacaConnector(paper_trading=True)
            mock_rest.assert_called_once_with(
                key_id='test_api_key',
                secret_key='test_api_secret',
                base_url='https://paper-api.alpaca.markets',
                api_version='v2'
            )
        
        # Test with custom API keys
        with patch('alpaca_trade_api.REST') as mock_rest:
            connector = AlpacaConnector(
                paper_trading=True,
                api_key='custom_key',
                api_secret='custom_secret'
            )
            mock_rest.assert_called_once_with(
                key_id='custom_key',
                secret_key='custom_secret',
                base_url='https://paper-api.alpaca.markets',
                api_version='v2'
            )
        
        # Test with live trading
        with patch('alpaca_trade_api.REST') as mock_rest:
            connector = AlpacaConnector(paper_trading=False)
            mock_rest.assert_called_once_with(
                key_id='test_api_key',
                secret_key='test_api_secret',
                base_url='https://api.alpaca.markets',
                api_version='v2'
            )
    
    def test_initialization_missing_credentials(self):
        """Test initialization with missing API credentials."""
        # Remove environment variables
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                AlpacaConnector()
    
    def test_get_account(self):
        """Test get_account method."""
        # Mock account response
        mock_account = MagicMock()
        mock_account.id = 'test_account_id'
        mock_account.cash = '10000.00'
        mock_account.portfolio_value = '15000.00'
        mock_account.equity = '15000.00'
        mock_account.buying_power = '20000.00'
        mock_account.initial_margin = '0.00'
        mock_account.maintenance_margin = '0.00'
        mock_account.status = 'ACTIVE'
        mock_account.trading_blocked = False
        mock_account.transfers_blocked = False
        mock_account.account_blocked = False
        mock_account.created_at = '2023-01-01T00:00:00Z'
        mock_account.shorting_enabled = True
        mock_account.long_market_value = '5000.00'
        mock_account.short_market_value = '0.00'
        mock_account.last_equity = '14500.00'
        
        self.api_mock.get_account.return_value = mock_account
        
        # Call method
        result = self.connector.get_account()
        
        # Verify API call
        self.api_mock.get_account.assert_called_once()
        
        # Verify result
        self.assertEqual(result['id'], 'test_account_id')
        self.assertEqual(result['cash'], 10000.00)
        self.assertEqual(result['portfolio_value'], 15000.00)
        self.assertEqual(result['equity'], 15000.00)
        self.assertEqual(result['buying_power'], 20000.00)
        self.assertEqual(result['status'], 'ACTIVE')
        self.assertEqual(result['equity_change_today'], 500.00)
        self.assertAlmostEqual(result['equity_change_pct'], 0.0344827586, places=6)
    
    def test_get_account_error(self):
        """Test get_account method with API error."""
        # Mock API error
        self.api_mock.get_account.side_effect = APIError(
            status_code=401,
            request=MagicMock(),
            body='{"message": "Invalid API credentials"}'
        )
        
        # Call method and verify exception is raised
        with self.assertRaises(Exception):
            self.connector.get_account()
    
    def test_place_order(self):
        """Test place_order method."""
        # Mock order response
        mock_order = MagicMock()
        mock_order.id = 'test_order_id'
        mock_order.client_order_id = 'test_client_order_id'
        mock_order.symbol = 'AAPL'
        mock_order.qty = '10'
        mock_order.filled_qty = '0'
        mock_order.side = 'buy'
        mock_order.type = 'market'
        mock_order.status = 'new'
        mock_order.created_at = '2023-01-01T00:00:00Z'
        mock_order.updated_at = None
        mock_order.submitted_at = '2023-01-01T00:00:00Z'
        mock_order.filled_at = None
        mock_order.limit_price = None
        mock_order.stop_price = None
        mock_order.filled_avg_price = None
        
        self.api_mock.submit_order.return_value = mock_order
        
        # Call method
        result = self.connector.place_order(
            symbol='AAPL',
            qty=10,
            side='buy'
        )
        
        # Verify API call
        self.api_mock.submit_order.assert_called_once_with(
            symbol='AAPL',
            qty=10,
            side='buy',
            type='market',
            time_in_force='day',
            limit_price=None,
            stop_price=None,
            client_order_id=None,
            extended_hours=False
        )
        
        # Verify result
        self.assertEqual(result['id'], 'test_order_id')
        self.assertEqual(result['symbol'], 'AAPL')
        self.assertEqual(result['qty'], 10.0)
        self.assertEqual(result['side'], 'buy')
        self.assertEqual(result['type'], 'market')
        self.assertEqual(result['status'], 'new')
    
    def test_place_order_with_limit(self):
        """Test place_order method with limit order."""
        # Mock order response
        mock_order = MagicMock()
        mock_order.id = 'test_order_id'
        mock_order.client_order_id = 'test_client_order_id'
        mock_order.symbol = 'AAPL'
        mock_order.qty = '10'
        mock_order.filled_qty = '0'
        mock_order.side = 'buy'
        mock_order.type = 'limit'
        mock_order.status = 'new'
        mock_order.created_at = '2023-01-01T00:00:00Z'
        mock_order.updated_at = None
        mock_order.submitted_at = '2023-01-01T00:00:00Z'
        mock_order.filled_at = None
        mock_order.limit_price = '150.00'
        mock_order.stop_price = None
        mock_order.filled_avg_price = None
        
        self.api_mock.submit_order.return_value = mock_order
        
        # Call method
        result = self.connector.place_order(
            symbol='AAPL',
            qty=10,
            side='buy',
            order_type='limit',
            limit_price=150.00
        )
        
        # Verify API call
        self.api_mock.submit_order.assert_called_once_with(
            symbol='AAPL',
            qty=10,
            side='buy',
            type='limit',
            time_in_force='day',
            limit_price=150.00,
            stop_price=None,
            client_order_id=None,
            extended_hours=False
        )
        
        # Verify result
        self.assertEqual(result['id'], 'test_order_id')
        self.assertEqual(result['symbol'], 'AAPL')
        self.assertEqual(result['qty'], 10.0)
        self.assertEqual(result['side'], 'buy')
        self.assertEqual(result['type'], 'limit')
        self.assertEqual(result['status'], 'new')
        self.assertEqual(result['limit_price'], 150.0)
    
    def test_place_order_validation_error(self):
        """Test place_order method with validation error."""
        # Test invalid side
        with self.assertRaises(ValueError):
            self.connector.place_order(
                symbol='AAPL',
                qty=10,
                side='invalid'
            )
        
        # Test invalid order type
        with self.assertRaises(ValueError):
            self.connector.place_order(
                symbol='AAPL',
                qty=10,
                side='buy',
                order_type='invalid'
            )
        
        # Test missing limit price for limit order
        with self.assertRaises(ValueError):
            self.connector.place_order(
                symbol='AAPL',
                qty=10,
                side='buy',
                order_type='limit'
            )
        
        # Test missing stop price for stop order
        with self.assertRaises(ValueError):
            self.connector.place_order(
                symbol='AAPL',
                qty=10,
                side='buy',
                order_type='stop'
            )
    
    def test_place_order_with_risk_management(self):
        """Test place_order_with_risk_management method."""
        # Mock responses
        mock_quote = {'ask_price': 150.00, 'bid_price': 149.90}
        mock_order = {
            'id': 'test_order_id',
            'symbol': 'AAPL',
            'qty': 10.0,
            'side': 'buy',
            'type': 'market',
            'status': 'new'
        }
        
        # Set up mocks
        self.connector.get_latest_quote = MagicMock(return_value=mock_quote)
        self.connector.place_order = MagicMock(return_value=mock_order)
        
        # Call method
        result = self.connector.place_order_with_risk_management(
            symbol='AAPL',
            side='buy',
            qty=10,
            confidence=0.8
        )
        
        # Verify method calls
        self.connector.get_latest_quote.assert_called_once_with('AAPL')
        self.connector.place_order.assert_called_once_with(
            symbol='AAPL',
            qty=10,
            side='buy',
            order_type='market',
            time_in_force='day'
        )
        
        # Verify result
        self.assertEqual(result['primary_order'], mock_order)
        self.assertEqual(result['risk_parameters']['confidence'], 0.8)
        self.assertEqual(result['risk_parameters']['current_price'], 150.00)
        
        # Verify stop loss and take profit calculations
        # For confidence 0.8, adjusted_stop_loss = 0.05 * (1.5 - 0.8) = 0.035
        # For confidence 0.8, adjusted_take_profit = 0.15 * 0.8 = 0.12
        self.assertAlmostEqual(result['risk_parameters']['stop_loss_percent'], 0.035)
        self.assertAlmostEqual(result['risk_parameters']['take_profit_percent'], 0.12)
        
        # Verify price calculations
        # Stop price = 150 * (1 - 0.035) = 144.75
        # Take profit = 150 * (1 + 0.12) = 168.00
        self.assertAlmostEqual(result['risk_parameters']['stop_loss_price'], 144.75)
        self.assertAlmostEqual(result['risk_parameters']['take_profit_price'], 168.00)
    
    def test_get_positions(self):
        """Test get_positions method."""
        # Mock positions response
        mock_position1 = MagicMock()
        mock_position1.symbol = 'AAPL'
        mock_position1.qty = '10'
        mock_position1.avg_entry_price = '150.00'
        mock_position1.market_value = '1600.00'
        mock_position1.cost_basis = '1500.00'
        mock_position1.unrealized_pl = '100.00'
        mock_position1.unrealized_plpc = '0.0666'
        mock_position1.current_price = '160.00'
        mock_position1.lastday_price = '155.00'
        mock_position1.change_today = '0.0322'
        
        mock_position2 = MagicMock()
        mock_position2.symbol = 'MSFT'
        mock_position2.qty = '5'
        mock_position2.avg_entry_price = '300.00'
        mock_position2.market_value = '1575.00'
        mock_position2.cost_basis = '1500.00'
        mock_position2.unrealized_pl = '75.00'
        mock_position2.unrealized_plpc = '0.05'
        mock_position2.current_price = '315.00'
        mock_position2.lastday_price = '310.00'
        mock_position2.change_today = '0.0161'
        
        self.api_mock.list_positions.return_value = [mock_position1, mock_position2]
        
        # Call method
        result = self.connector.get_positions()
        
        # Verify API call
        self.api_mock.list_positions.assert_called_once()
        
        # Verify result
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['symbol'], 'AAPL')
        self.assertEqual(result[0]['qty'], 10.0)
        self.assertEqual(result[0]['avg_entry_price'], 150.0)
        self.assertEqual(result[0]['market_value'], 1600.0)
        self.assertEqual(result[0]['unrealized_pl'], 100.0)
        self.assertEqual(result[0]['side'], 'long')
        
        self.assertEqual(result[1]['symbol'], 'MSFT')
        self.assertEqual(result[1]['qty'], 5.0)
        self.assertEqual(result[1]['avg_entry_price'], 300.0)
        self.assertEqual(result[1]['market_value'], 1575.0)
        self.assertEqual(result[1]['unrealized_pl'], 75.0)
        self.assertEqual(result[1]['side'], 'long')
    
    def test_get_position(self):
        """Test get_position method."""
        # Mock position response
        mock_position = MagicMock()
        mock_position.symbol = 'AAPL'
        mock_position.qty = '10'
        mock_position.avg_entry_price = '150.00'
        mock_position.market_value = '1600.00'
        mock_position.cost_basis = '1500.00'
        mock_position.unrealized_pl = '100.00'
        mock_position.unrealized_plpc = '0.0666'
        mock_position.current_price = '160.00'
        mock_position.lastday_price = '155.00'
        mock_position.change_today = '0.0322'
        
        self.api_mock.get_position.return_value = mock_position
        
        # Call method
        result = self.connector.get_position('AAPL')
        
        # Verify API call
        self.api_mock.get_position.assert_called_once_with('AAPL')
        
        # Verify result
        self.assertEqual(result['symbol'], 'AAPL')
        self.assertEqual(result['qty'], 10.0)
        self.assertEqual(result['avg_entry_price'], 150.0)
        self.assertEqual(result['market_value'], 1600.0)
        self.assertEqual(result['unrealized_pl'], 100.0)
        self.assertEqual(result['side'], 'long')
    
    def test_get_position_not_found(self):
        """Test get_position method with position not found."""
        # Mock API error for position not found
        self.api_mock.get_position.side_effect = APIError(
            status_code=404,
            request=MagicMock(),
            body='{"message": "position does not exist"}'
        )
        
        # Call method
        result = self.connector.get_position('AAPL')
        
        # Verify API call
        self.api_mock.get_position.assert_called_once_with('AAPL')
        
        # Verify result is None
        self.assertIsNone(result)
    
    def test_cancel_order(self):
        """Test cancel_order method."""
        # Call method
        result = self.connector.cancel_order('test_order_id')
        
        # Verify API call
        self.api_mock.cancel_order.assert_called_once_with('test_order_id')
        
        # Verify result
        self.assertTrue(result)
    
    def test_cancel_order_error(self):
        """Test cancel_order method with API error."""
        # Mock API error
        self.api_mock.cancel_order.side_effect = APIError(
            status_code=404,
            request=MagicMock(),
            body='{"message": "order not found"}'
        )
        
        # Call method
        result = self.connector.cancel_order('test_order_id')
        
        # Verify API call
        self.api_mock.cancel_order.assert_called_once_with('test_order_id')
        
        # Verify result is False
        self.assertFalse(result)
    
    def test_get_latest_quote(self):
        """Test get_latest_quote method."""
        # Mock quote response
        mock_quote = MagicMock()
        mock_quote.ask_price = '150.10'
        mock_quote.ask_size = '100'
        mock_quote.bid_price = '149.90'
        mock_quote.bid_size = '200'
        mock_quote.timestamp = 1672531200000000000  # 2023-01-01T00:00:00Z in nanoseconds
        
        self.api_mock.get_latest_quote.return_value = mock_quote
        
        # Call method
        result = self.connector.get_latest_quote('AAPL')
        
        # Verify API call
        self.api_mock.get_latest_quote.assert_called_once_with('AAPL')
        
        # Verify result
        self.assertEqual(result['symbol'], 'AAPL')
        self.assertEqual(result['ask_price'], 150.10)
        self.assertEqual(result['ask_size'], 100)
        self.assertEqual(result['bid_price'], 149.90)
        self.assertEqual(result['bid_size'], 200)
        self.assertEqual(result['timestamp'], 1672531200000000000)
    
    def test_close_position(self):
        """Test close_position method."""
        # Mock position response
        mock_position = {
            'symbol': 'AAPL',
            'qty': 10.0,
            'side': 'long',
            'avg_entry_price': 150.0,
            'market_value': 1600.0,
            'unrealized_pl': 100.0
        }
        
        # Mock order response
        mock_order = {
            'id': 'test_order_id',
            'symbol': 'AAPL',
            'qty': 10.0,
            'side': 'sell',
            'type': 'market',
            'status': 'new'
        }
        
        # Set up mocks
        self.connector.get_position = MagicMock(return_value=mock_position)
        self.connector.place_order = MagicMock(return_value=mock_order)
        
        # Call method
        result = self.connector.close_position('AAPL')
        
        # Verify method calls
        self.connector.get_position.assert_called_once_with('AAPL')
        self.connector.place_order.assert_called_once_with(
            symbol='AAPL',
            qty=10.0,
            side='sell',
            order_type='market',
            time_in_force='day'
        )
        
        # Verify result
        self.assertEqual(result, mock_order)
    
    def test_close_position_not_found(self):
        """Test close_position method with position not found."""
        # Mock position not found
        self.connector.get_position = MagicMock(return_value=None)
        
        # Call method
        result = self.connector.close_position('AAPL')
        
        # Verify method calls
        self.connector.get_position.assert_called_once_with('AAPL')
        self.connector.place_order.assert_not_called()
        
        # Verify result
        self.assertEqual(result['status'], 'no_position')
        self.assertEqual(result['symbol'], 'AAPL')


if __name__ == '__main__':
    unittest.main()
