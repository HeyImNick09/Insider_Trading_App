"""
Unit tests for TradeExecutor class.
"""
import unittest
from unittest.mock import patch, MagicMock, call
import threading
import time
from datetime import datetime, timedelta

import pytest

from ..utils.trade_executor import TradeExecutor
from ..utils.signal_evaluator import SignalEvaluator
from ..connectors.alpaca_connector import AlpacaConnector


class TestTradeExecutor(unittest.TestCase):
    """Test cases for TradeExecutor class."""
    
    def setUp(self):
        """Set up test environment."""
        # Create mock objects
        self.alpaca_mock = MagicMock(spec=AlpacaConnector)
        self.evaluator_mock = MagicMock(spec=SignalEvaluator)
        
        # Create TradeExecutor instance with mocked dependencies
        self.executor = TradeExecutor(
            alpaca_connector=self.alpaca_mock,
            signal_evaluator=self.evaluator_mock,
            max_position_size=0.1,
            max_positions=10,
            check_interval_seconds=1,  # Use short interval for testing
            circuit_breaker_daily_loss=0.03,
            circuit_breaker_max_drawdown=0.15
        )
    
    def tearDown(self):
        """Clean up after tests."""
        # Stop executor if running
        if self.executor.running:
            self.executor.stop()
    
    def test_initialization(self):
        """Test TradeExecutor initialization."""
        # Verify initialization parameters
        self.assertEqual(self.executor.alpaca, self.alpaca_mock)
        self.assertEqual(self.executor.evaluator, self.evaluator_mock)
        self.assertEqual(self.executor.max_position_size, 0.1)
        self.assertEqual(self.executor.max_positions, 10)
        self.assertEqual(self.executor.check_interval, 1)
        self.assertEqual(self.executor.circuit_breaker_daily_loss, 0.03)
        self.assertEqual(self.executor.circuit_breaker_max_drawdown, 0.15)
        
        # Verify initial state
        self.assertFalse(self.executor.running)
        self.assertIsNone(self.executor.thread)
        self.assertFalse(self.executor.circuit_breaker_triggered)
        self.assertIsNone(self.executor.last_check_time)
        self.assertIsNone(self.executor.daily_starting_value)
        self.assertEqual(self.executor.processed_signal_ids, set())
    
    def test_start_stop(self):
        """Test start and stop methods."""
        # Start executor
        self.executor.start()
        
        # Verify running state
        self.assertTrue(self.executor.running)
        self.assertIsNotNone(self.executor.thread)
        self.assertTrue(self.executor.thread.is_alive())
        
        # Stop executor
        self.executor.stop()
        
        # Verify stopped state
        self.assertFalse(self.executor.running)
        
        # Wait for thread to terminate
        self.executor.thread.join(timeout=2.0)
        self.assertFalse(self.executor.thread.is_alive())
    
    def test_start_already_running(self):
        """Test start method when already running."""
        # Start executor
        self.executor.start()
        
        # Get thread reference
        original_thread = self.executor.thread
        
        # Start again
        self.executor.start()
        
        # Verify thread is the same (no new thread created)
        self.assertEqual(self.executor.thread, original_thread)
        
        # Stop executor
        self.executor.stop()
    
    @patch('time.sleep', return_value=None)  # Mock sleep to speed up test
    def test_execution_loop_market_closed(self, mock_sleep):
        """Test execution loop when market is closed."""
        # Mock clock response
        self.alpaca_mock.get_clock.return_value = {
            'is_open': False,
            'next_open': datetime.now().isoformat(),
            'next_close': (datetime.now() + timedelta(hours=6)).isoformat(),
            'timestamp': datetime.now().isoformat()
        }
        
        # Start executor with patched _execution_loop
        with patch.object(self.executor, '_execution_loop', wraps=self.executor._execution_loop) as mock_loop:
            self.executor.start()
            
            # Wait for execution loop to run
            time.sleep(0.1)
            
            # Stop executor
            self.executor.stop()
            
            # Verify clock was checked
            self.alpaca_mock.get_clock.assert_called()
            
            # Verify no signals were fetched
            mock_loop.assert_called()
            self.executor._get_current_signals.assert_not_called()
            self.evaluator_mock.get_best_signals.assert_not_called()
    
    @patch('time.sleep', return_value=None)  # Mock sleep to speed up test
    def test_execution_loop_circuit_breaker_triggered(self, mock_sleep):
        """Test execution loop when circuit breaker is triggered."""
        # Mock clock response
        self.alpaca_mock.get_clock.return_value = {
            'is_open': True,
            'next_open': datetime.now().isoformat(),
            'next_close': (datetime.now() + timedelta(hours=6)).isoformat(),
            'timestamp': datetime.now().isoformat()
        }
        
        # Set circuit breaker triggered
        self.executor.circuit_breaker_triggered = True
        
        # Start executor with patched _check_circuit_breaker
        with patch.object(self.executor, '_check_circuit_breaker', return_value=True) as mock_check:
            self.executor.start()
            
            # Wait for execution loop to run
            time.sleep(0.1)
            
            # Stop executor
            self.executor.stop()
            
            # Verify circuit breaker was checked
            mock_check.assert_called()
            
            # Verify no signals were fetched
            self.executor._get_current_signals.assert_not_called()
            self.evaluator_mock.get_best_signals.assert_not_called()
    
    @patch('time.sleep', return_value=None)  # Mock sleep to speed up test
    def test_execution_loop_normal_operation(self, mock_sleep):
        """Test execution loop normal operation."""
        # Mock clock response
        self.alpaca_mock.get_clock.return_value = {
            'is_open': True,
            'next_open': datetime.now().isoformat(),
            'next_close': (datetime.now() + timedelta(hours=6)).isoformat(),
            'timestamp': datetime.now().isoformat()
        }
        
        # Mock circuit breaker check
        self.executor._check_circuit_breaker = MagicMock(return_value=False)
        
        # Mock signals
        mock_signals = [
            {'id': '1', 'symbol': 'AAPL', 'confidence': 0.9, 'direction': 'buy'},
            {'id': '2', 'symbol': 'MSFT', 'confidence': 0.8, 'direction': 'buy'}
        ]
        self.executor._get_current_signals = MagicMock(return_value=mock_signals)
        
        # Mock best signals
        mock_best_signals = [mock_signals[0]]  # Only AAPL is selected
        self.evaluator_mock.get_best_signals.return_value = mock_best_signals
        
        # Mock account and positions
        self.alpaca_mock.get_account.return_value = {'portfolio_value': 100000.0}
        self.alpaca_mock.get_positions.return_value = []
        
        # Mock execute trades
        self.executor._execute_trades = MagicMock()
        
        # Start executor
        self.executor.start()
        
        # Wait for execution loop to run
        time.sleep(0.1)
        
        # Stop executor
        self.executor.stop()
        
        # Verify methods were called
        self.alpaca_mock.get_clock.assert_called()
        self.executor._check_circuit_breaker.assert_called()
        self.executor._get_current_signals.assert_called()
        self.alpaca_mock.get_positions.assert_called()
        self.alpaca_mock.get_account.assert_called()
        
        # Verify best signals were fetched
        self.evaluator_mock.get_best_signals.assert_called_with(
            signals=mock_signals,
            limit=10,  # max_positions
            current_positions=[],
            portfolio_value=100000.0
        )
        
        # Verify trades were executed
        self.executor._execute_trades.assert_called_with(mock_best_signals, 100000.0, [])
    
    def test_execute_trades(self):
        """Test _execute_trades method."""
        # Mock signals
        mock_signals = [
            {'id': '1', 'symbol': 'AAPL', 'confidence': 0.9, 'direction': 'buy'},
            {'id': '2', 'symbol': 'MSFT', 'confidence': 0.8, 'direction': 'buy'}
        ]
        
        # Mock position sizing
        self.evaluator_mock.calculate_position_size.return_value = (10000.0, {})
        
        # Mock risk parameters
        self.evaluator_mock.calculate_risk_parameters.return_value = {
            'stop_price': 145.0,
            'target_price': 165.0
        }
        
        # Mock latest quote
        self.alpaca_mock.get_latest_quote.return_value = {'ask_price': 150.0}
        
        # Mock order placement
        self.alpaca_mock.place_order_with_risk_management.return_value = {
            'primary_order': {'id': 'test_order_id'},
            'risk_parameters': {}
        }
        
        # Execute trades
        self.executor._execute_trades(mock_signals, 100000.0, [])
        
        # Verify methods were called
        self.evaluator_mock.calculate_position_size.assert_called_with(
            signal=mock_signals[0],
            portfolio_value=100000.0,
            max_position_size=0.1
        )
        
        self.alpaca_mock.get_latest_quote.assert_called_with('AAPL')
        
        # Verify order was placed
        self.alpaca_mock.place_order_with_risk_management.assert_called_with(
            symbol='AAPL',
            side='buy',
            qty=66,  # 10000 / 150 = 66.66, rounded down to 66
            confidence=0.9
        )
        
        # Verify signal was recorded
        self.assertIn('1', self.executor.processed_signal_ids)
    
    def test_execute_trades_skip_processed_signal(self):
        """Test _execute_trades method skips processed signals."""
        # Add signal to processed set
        self.executor.processed_signal_ids.add('1')
        
        # Mock signals
        mock_signals = [
            {'id': '1', 'symbol': 'AAPL', 'confidence': 0.9, 'direction': 'buy'}
        ]
        
        # Execute trades
        self.executor._execute_trades(mock_signals, 100000.0, [])
        
        # Verify no methods were called
        self.evaluator_mock.calculate_position_size.assert_not_called()
        self.alpaca_mock.get_latest_quote.assert_not_called()
        self.alpaca_mock.place_order_with_risk_management.assert_not_called()
    
    def test_execute_trades_skip_existing_position(self):
        """Test _execute_trades method skips symbols with existing positions."""
        # Mock signals
        mock_signals = [
            {'id': '1', 'symbol': 'AAPL', 'confidence': 0.9, 'direction': 'buy'}
        ]
        
        # Execute trades with AAPL in current positions
        self.executor._execute_trades(mock_signals, 100000.0, ['AAPL'])
        
        # Verify no methods were called
        self.evaluator_mock.calculate_position_size.assert_not_called()
        self.alpaca_mock.get_latest_quote.assert_not_called()
        self.alpaca_mock.place_order_with_risk_management.assert_not_called()
    
    def test_check_circuit_breaker_new_day(self):
        """Test _check_circuit_breaker method on a new day."""
        # Set up initial state
        self.executor.daily_starting_value = 100000.0
        self.executor.last_check_time = datetime.now() - timedelta(days=1)
        self.executor.circuit_breaker_triggered = True
        
        # Mock account response
        self.alpaca_mock.get_account.return_value = {
            'portfolio_value': 102000.0  # Up 2%
        }
        
        # Check circuit breaker
        result = self.executor._check_circuit_breaker()
        
        # Verify result
        self.assertFalse(result)  # Circuit breaker should be reset
        self.assertFalse(self.executor.circuit_breaker_triggered)
        self.assertEqual(self.executor.daily_starting_value, 102000.0)  # Updated for new day
    
    def test_check_circuit_breaker_daily_loss_trigger(self):
        """Test _check_circuit_breaker method with daily loss trigger."""
        # Set up initial state
        self.executor.daily_starting_value = 100000.0
        self.executor.last_check_time = datetime.now() - timedelta(hours=1)
        
        # Mock account response
        self.alpaca_mock.get_account.return_value = {
            'portfolio_value': 96000.0  # Down 4%, exceeds 3% threshold
        }
        
        # Check circuit breaker
        result = self.executor._check_circuit_breaker()
        
        # Verify result
        self.assertTrue(result)  # Circuit breaker should trigger
        self.assertTrue(self.executor.circuit_breaker_triggered)
    
    def test_check_circuit_breaker_drawdown_trigger(self):
        """Test _check_circuit_breaker method with drawdown trigger."""
        # Set up initial state
        self.executor.daily_starting_value = 100000.0
        self.executor.last_check_time = datetime.now() - timedelta(hours=1)
        
        # Mock account response
        self.alpaca_mock.get_account.return_value = {
            'portfolio_value': 98000.0  # Down 2%, below daily loss threshold
        }
        
        # Mock portfolio history with significant drawdown
        self.alpaca_mock.get_portfolio_history.return_value = {
            'equity': [100000.0, 98000.0, 97000.0, 95000.0, 85000.0, 98000.0],  # 15% drawdown from peak
            'timestamp': [1, 2, 3, 4, 5, 6]
        }
        
        # Check circuit breaker
        result = self.executor._check_circuit_breaker()
        
        # Verify result
        self.assertTrue(result)  # Circuit breaker should trigger
        self.assertTrue(self.executor.circuit_breaker_triggered)
    
    def test_reset_circuit_breaker(self):
        """Test reset_circuit_breaker method."""
        # Set circuit breaker triggered
        self.executor.circuit_breaker_triggered = True
        
        # Reset circuit breaker
        self.executor.reset_circuit_breaker()
        
        # Verify circuit breaker is reset
        self.assertFalse(self.executor.circuit_breaker_triggered)
    
    def test_get_status(self):
        """Test get_status method."""
        # Set up state
        self.executor.running = True
        self.executor.circuit_breaker_triggered = False
        self.executor.last_check_time = datetime.now()
        self.executor.daily_starting_value = 100000.0
        self.executor.processed_signal_ids = {'1', '2', '3'}
        
        # Get status
        status = self.executor.get_status()
        
        # Verify status
        self.assertTrue(status['running'])
        self.assertFalse(status['circuit_breaker_triggered'])
        self.assertEqual(status['last_check_time'], self.executor.last_check_time.isoformat())
        self.assertEqual(status['daily_starting_value'], 100000.0)
        self.assertEqual(status['processed_signals_count'], 3)
        self.assertEqual(status['max_positions'], 10)
        self.assertEqual(status['max_position_size'], 0.1)
        self.assertEqual(status['circuit_breaker_daily_loss'], 0.03)
        self.assertEqual(status['circuit_breaker_max_drawdown'], 0.15)
    
    def test_update_processed_signals(self):
        """Test _update_processed_signals method."""
        # Mock signals
        mock_signals = [
            {'id': '1', 'symbol': 'AAPL'},
            {'id': '2', 'symbol': 'MSFT'},
            {'id': '3', 'symbol': 'GOOGL'}
        ]
        
        # Update processed signals
        self.executor._update_processed_signals(mock_signals)
        
        # Verify processed signals
        self.assertEqual(self.executor.processed_signal_ids, {'1', '2', '3'})
        
        # Test limit enforcement
        # Create 1000 signals
        many_signals = [{'id': str(i)} for i in range(1000)]
        
        # Update processed signals
        self.executor._update_processed_signals(many_signals)
        
        # Verify processed signals are limited to 500
        self.assertEqual(len(self.executor.processed_signal_ids), 500)


if __name__ == '__main__':
    unittest.main()
