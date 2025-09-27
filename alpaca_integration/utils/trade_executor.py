"""
TradeExecutor class for automated signal-based trading.
"""
import logging
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple, Set

from ..connectors.alpaca_connector import AlpacaConnector
from ..utils.signal_evaluator import SignalEvaluator
from ..config import settings

logger = logging.getLogger(__name__)

class TradeExecutor:
    """
    Executes trades based on signals with comprehensive risk management.
    Implements professional-grade trading automation with position sizing,
    stop-loss/take-profit, and circuit breaker functionality.
    """
    
    def __init__(
        self,
        alpaca_connector: AlpacaConnector,
        signal_evaluator: SignalEvaluator,
        max_position_size: float = None,
        max_positions: int = None,
        check_interval_seconds: int = 60,
        circuit_breaker_daily_loss: float = None,
        circuit_breaker_max_drawdown: float = None
    ):
        """
        Initialize trade executor
        
        Args:
            alpaca_connector: Alpaca API connector
            signal_evaluator: Signal evaluator
            max_position_size: Maximum position size as fraction of portfolio
            max_positions: Maximum number of open positions
            check_interval_seconds: Interval between signal checks in seconds
            circuit_breaker_daily_loss: Daily loss percentage that triggers circuit breaker
            circuit_breaker_max_drawdown: Maximum drawdown percentage that triggers circuit breaker
        """
        self.alpaca = alpaca_connector
        self.evaluator = signal_evaluator
        self.max_position_size = max_position_size or settings.MAX_POSITION_SIZE
        self.max_positions = max_positions or settings.MAX_POSITIONS
        self.check_interval = check_interval_seconds
        self.circuit_breaker_daily_loss = circuit_breaker_daily_loss or settings.CIRCUIT_BREAKER_DAILY_LOSS
        self.circuit_breaker_max_drawdown = circuit_breaker_max_drawdown or 0.15  # 15% default
        
        # Runtime state
        self.running = False
        self.thread = None
        self.circuit_breaker_triggered = False
        self.last_check_time = None
        self.daily_starting_value = None
        self.processed_signal_ids: Set[str] = set()
        
        logger.info(f"Initialized trade executor with max position size: {self.max_position_size}")
    
    def start(self):
        """Start the trade execution loop"""
        if self.running:
            logger.warning("Trade executor already running")
            return
        
        self.running = True
        self.circuit_breaker_triggered = False
        self.thread = threading.Thread(target=self._execution_loop)
        self.thread.daemon = True
        self.thread.start()
        
        logger.info("Trade executor started")
    
    def stop(self):
        """Stop the trade execution loop"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5.0)
        logger.info("Trade executor stopped")
    
    def _execution_loop(self):
        """Main execution loop"""
        while self.running:
            try:
                # Check market hours
                clock = self.alpaca.get_clock()
                if not clock['is_open']:
                    logger.info("Market is closed, waiting...")
                    time.sleep(self.check_interval)
                    continue
                
                # Check circuit breaker
                if self._check_circuit_breaker():
                    logger.warning("Circuit breaker triggered, stopping trading")
                    time.sleep(self.check_interval)
                    continue
                
                # Get current signals
                signals = self._get_current_signals()
                
                # Get current positions
                positions = self.alpaca.get_positions()
                position_symbols = [p['symbol'] for p in positions]
                
                # Get account information
                account = self.alpaca.get_account()
                portfolio_value = account['portfolio_value']
                
                # Get best signals for trading
                best_signals = self.evaluator.get_best_signals(
                    signals=signals,
                    limit=self.max_positions,
                    current_positions=position_symbols,
                    portfolio_value=portfolio_value
                )
                
                # Execute trades based on signals
                self._execute_trades(best_signals, portfolio_value, position_symbols)
                
                # Update processed signal IDs
                self._update_processed_signals(best_signals)
                
                # Wait for next check
                self.last_check_time = datetime.now()
                time.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"Error in execution loop: {e}")
                time.sleep(self.check_interval)
    
    def _get_current_signals(self) -> List[Dict[str, Any]]:
        """
        Get current signals from the signals page
        
        Returns:
            List of signal dictionaries
        """
        # This would be implemented to fetch signals from your database or API
        # For now, return a placeholder
        return []
    
    def _execute_trades(
        self, 
        signals: List[Dict[str, Any]], 
        portfolio_value: float,
        current_positions: List[str]
    ):
        """
        Execute trades based on signals
        
        Args:
            signals: List of signals to trade
            portfolio_value: Current portfolio value
            current_positions: List of symbols with existing positions
        """
        if not signals:
            logger.info("No signals to trade")
            return
        
        # Check if we have room for new positions
        if len(current_positions) >= self.max_positions:
            logger.info(f"Maximum positions ({self.max_positions}) reached")
            return
        
        # Calculate available positions
        available_positions = self.max_positions - len(current_positions)
        
        # Process each signal
        for signal in signals[:available_positions]:
            # Skip if we already processed this signal
            if signal.get('id') in self.processed_signal_ids:
                logger.debug(f"Signal {signal.get('id')} already processed, skipping")
                continue
                
            symbol = signal.get('symbol')
            
            # Skip if we already have a position in this symbol
            if symbol in current_positions:
                logger.info(f"Already have position in {symbol}, skipping")
                continue
            
            # Determine side based on signal direction
            direction = signal.get('direction', '').lower()
            if direction not in ['buy', 'sell']:
                logger.warning(f"Unknown direction for signal: {direction}")
                continue
            
            # Get current price
            try:
                latest_quote = self.alpaca.get_latest_quote(symbol)
                current_price = latest_quote['ask_price']
            except Exception as e:
                logger.error(f"Error getting price for {symbol}: {e}")
                continue
            
            # Calculate position size with risk management
            position_size, position_metadata = self.evaluator.calculate_position_size(
                signal=signal,
                portfolio_value=portfolio_value,
                max_position_size=self.max_position_size
            )
            
            # Calculate quantity
            qty = int(position_size / current_price)
            if qty <= 0:
                logger.warning(f"Calculated quantity for {symbol} is {qty}, skipping")
                continue
            
            # Calculate risk parameters
            risk_params = self.evaluator.calculate_risk_parameters(
                signal=signal,
                current_price=current_price,
                position_size=position_size * qty
            )
            
            # Place order with risk management
            try:
                order_result = self.alpaca.place_order_with_risk_management(
                    symbol=symbol,
                    side=direction,
                    qty=qty,
                    confidence=signal.get('confidence', 0.7)
                )
                
                logger.info(f"Placed {direction} order for {qty} shares of {symbol}")
                
                # Store trade information for tracking
                self._record_trade(signal, order_result, qty, current_price, risk_params)
                
                # Add to processed signals
                self.processed_signal_ids.add(signal.get('id'))
            except Exception as e:
                logger.error(f"Error placing order for {symbol}: {e}")
    
    def _record_trade(
        self, 
        signal: Dict[str, Any], 
        order_result: Dict[str, Any],
        qty: int, 
        price: float,
        risk_params: Dict[str, Any]
    ):
        """
        Record trade information for tracking
        
        Args:
            signal: Signal that triggered the trade
            order_result: Order result from Alpaca
            qty: Quantity of shares
            price: Current price
            risk_params: Risk parameters
        """
        # This would be implemented to store trade information in your database
        # For now, just log it
        logger.info(f"Trade recorded: {order_result['primary_order']['id']} for {signal.get('symbol')}")
        logger.info(f"Risk parameters: Stop at {risk_params['stop_price']}, Target at {risk_params['target_price']}")
    
    def _check_circuit_breaker(self) -> bool:
        """
        Check if circuit breaker should be triggered
        
        Returns:
            True if circuit breaker should be triggered, False otherwise
        """
        try:
            # Get account information
            account = self.alpaca.get_account()
            current_value = float(account['portfolio_value'])
            
            # Initialize daily starting value if needed
            if not self.daily_starting_value:
                self.daily_starting_value = current_value
                return False
            
            # Check if it's a new day
            now = datetime.now()
            if self.last_check_time and now.date() > self.last_check_time.date():
                # Reset daily starting value for new day
                self.daily_starting_value = current_value
                # Reset circuit breaker if it was triggered
                if self.circuit_breaker_triggered:
                    logger.info("New day, resetting circuit breaker")
                    self.circuit_breaker_triggered = False
                return False
            
            # Calculate daily loss
            daily_loss_pct = (self.daily_starting_value - current_value) / self.daily_starting_value
            
            # Check daily loss circuit breaker
            if daily_loss_pct >= self.circuit_breaker_daily_loss:
                logger.warning(f"Circuit breaker triggered: Daily loss {daily_loss_pct:.2%} exceeds threshold {self.circuit_breaker_daily_loss:.2%}")
                self.circuit_breaker_triggered = True
                return True
            
            # Get portfolio history for drawdown calculation
            history = self.alpaca.get_portfolio_history(period='1M', timeframe='1D')
            if history and 'equity' in history and len(history['equity']) > 1:
                equity_series = history['equity']
                # Calculate drawdown
                peak = max(equity_series)
                current = equity_series[-1]
                drawdown = (peak - current) / peak
                
                # Check drawdown circuit breaker
                if drawdown >= self.circuit_breaker_max_drawdown:
                    logger.warning(f"Circuit breaker triggered: Drawdown {drawdown:.2%} exceeds threshold {self.circuit_breaker_max_drawdown:.2%}")
                    self.circuit_breaker_triggered = True
                    return True
            
            return self.circuit_breaker_triggered
        except Exception as e:
            logger.error(f"Error checking circuit breaker: {e}")
            return False
    
    def _update_processed_signals(self, signals: List[Dict[str, Any]]):
        """
        Update the set of processed signal IDs
        
        Args:
            signals: List of signals that were considered for trading
        """
        # Add new signal IDs
        for signal in signals:
            if 'id' in signal:
                self.processed_signal_ids.add(signal['id'])
        
        # Limit the size of the set to prevent memory issues
        if len(self.processed_signal_ids) > 1000:
            # Convert to list, keep the 500 most recent
            signal_list = list(self.processed_signal_ids)
            self.processed_signal_ids = set(signal_list[-500:])
    
    def reset_circuit_breaker(self):
        """Reset the circuit breaker"""
        self.circuit_breaker_triggered = False
        logger.info("Circuit breaker reset")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current status of the trade executor
        
        Returns:
            Status dictionary
        """
        return {
            'running': self.running,
            'circuit_breaker_triggered': self.circuit_breaker_triggered,
            'last_check_time': self.last_check_time.isoformat() if self.last_check_time else None,
            'daily_starting_value': self.daily_starting_value,
            'processed_signals_count': len(self.processed_signal_ids),
            'max_positions': self.max_positions,
            'max_position_size': self.max_position_size,
            'circuit_breaker_daily_loss': self.circuit_breaker_daily_loss,
            'circuit_breaker_max_drawdown': self.circuit_breaker_max_drawdown
        }
