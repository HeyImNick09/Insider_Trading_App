"""
Trading strategy module for the insider trading application.
This module provides strategies for executing trades based on insider filing signals.
"""

import os
import logging
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import time

# Import broker integration components
from broker_integration import (
    BrokerInterface, 
    BrokerManager,
    InsiderTradingSignalGenerator
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database path from environment or default
SQLITE_DB_PATH = os.environ.get("SQLITE_DB_PATH", "insider_trading.db")

class TradingStrategy:
    """Base class for trading strategies"""
    
    def __init__(self, broker_manager: BrokerManager, risk_profile: Dict[str, Any]):
        """Initialize trading strategy"""
        self.broker_manager = broker_manager
        self.risk_profile = risk_profile
        self.signal_generator = InsiderTradingSignalGenerator(SQLITE_DB_PATH)
    
    def execute(self) -> Dict[str, Any]:
        """Execute trading strategy"""
        raise NotImplementedError("Subclasses must implement execute method")
    
    def _get_account_value(self, broker_name: Optional[str] = None) -> float:
        """Get account value from broker"""
        try:
            account_info = self.broker_manager.get_account_info(broker_name)
            
            # Different brokers have different account info structures
            # We'll try to handle the most common ones
            if "account" in account_info:
                # Alpaca style
                return float(account_info["account"].get("equity", 0))
            elif "securitiesAccount" in account_info:
                # TD Ameritrade style
                return float(account_info["securitiesAccount"].get("currentBalances", {}).get("liquidationValue", 0))
            elif "totalCashValue" in account_info:
                # Interactive Brokers style
                return float(account_info["totalCashValue"])
            else:
                # Generic fallback
                return 0.0
        except Exception as e:
            logger.error(f"Error getting account value: {str(e)}")
            return 0.0
    
    def _calculate_position_size(self, signal: Dict[str, Any], account_value: float) -> float:
        """Calculate position size based on signal confidence and risk profile"""
        # Get base position size from signal
        base_size = signal.get("position_size", self.risk_profile.get("max_position_size", 0.05))
        
        # Calculate dollar amount
        dollar_amount = account_value * base_size
        
        # Apply volatility adjustment if available
        volatility_adjustment = self.risk_profile.get("volatility_adjustment", 1.0)
        dollar_amount = dollar_amount * volatility_adjustment
        
        # Apply market condition adjustment if available
        market_condition = self.risk_profile.get("market_condition", "neutral")
        if market_condition == "bullish":
            dollar_amount *= 1.2
        elif market_condition == "bearish":
            dollar_amount *= 0.8
        
        return dollar_amount
    
    def _calculate_stop_loss(self, signal: Dict[str, Any], entry_price: float) -> float:
        """Calculate stop loss price based on signal confidence and risk profile"""
        # Base stop loss percentage
        stop_loss_percent = self.risk_profile.get("stop_loss_percent", 0.05)
        
        # Adjust based on signal confidence
        confidence = signal.get("confidence", 0.8)
        adjusted_stop_loss = stop_loss_percent * (1.1 - confidence * 0.2)  # Tighter for higher confidence
        
        # Calculate price
        if signal["signal_type"] == "BUY":
            return entry_price * (1 - adjusted_stop_loss)
        else:
            return entry_price * (1 + adjusted_stop_loss)
    
    def _calculate_take_profit(self, signal: Dict[str, Any], entry_price: float) -> float:
        """Calculate take profit price based on signal confidence and risk profile"""
        # Base take profit percentage
        take_profit_percent = self.risk_profile.get("take_profit_percent", 0.15)
        
        # Adjust based on signal confidence
        confidence = signal.get("confidence", 0.8)
        adjusted_take_profit = take_profit_percent * (0.8 + confidence * 0.4)  # Higher for higher confidence
        
        # Calculate price
        if signal["signal_type"] == "BUY":
            return entry_price * (1 + adjusted_take_profit)
        else:
            return entry_price * (1 - adjusted_take_profit)
    
    def _check_sector_exposure(self, symbol: str, broker_name: Optional[str] = None) -> bool:
        """Check if adding this position would exceed sector exposure limits"""
        try:
            # Get current positions
            positions = self.broker_manager.get_positions(broker_name)
            
            # In a real implementation, we would:
            # 1. Get the sector for the symbol
            # 2. Calculate current exposure to that sector
            # 3. Check against max_sector_exposure
            
            # For now, we'll just return True (allow trade)
            return True
        except Exception as e:
            logger.error(f"Error checking sector exposure: {str(e)}")
            return False
    
    def _check_circuit_breaker(self, broker_name: Optional[str] = None) -> bool:
        """Check if circuit breaker should prevent trading"""
        try:
            # Get account info
            account_info = self.broker_manager.get_account_info(broker_name)
            
            # In a real implementation, we would:
            # 1. Check recent drawdown
            # 2. Compare against circuit_breaker_threshold
            # 3. Return False if threshold exceeded
            
            # For now, we'll just return True (allow trading)
            return True
        except Exception as e:
            logger.error(f"Error checking circuit breaker: {str(e)}")
            return True  # Default to allowing trades
    
    def _log_trade(self, signal: Dict[str, Any], order_result: Dict[str, Any], trade_plan: Dict[str, Any]) -> None:
        """Log trade to database"""
        try:
            conn = sqlite3.connect(SQLITE_DB_PATH)
            cursor = conn.cursor()
            
            # Create trades table if it doesn't exist
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                signal_type TEXT NOT NULL,
                confidence REAL,
                quantity REAL,
                entry_price REAL,
                stop_loss REAL,
                take_profit REAL,
                order_id TEXT,
                status TEXT,
                insider_filing_id INTEGER,
                trade_plan TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            # Insert trade record
            cursor.execute('''
            INSERT INTO trades (
                symbol, signal_type, confidence, quantity, entry_price,
                stop_loss, take_profit, order_id, status, insider_filing_id, trade_plan
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                signal["symbol"],
                signal["signal_type"],
                signal.get("confidence", 0),
                trade_plan.get("quantity", 0),
                trade_plan.get("entry_price", 0),
                trade_plan.get("stop_loss", 0),
                trade_plan.get("take_profit", 0),
                order_result.get("orderId", ""),
                order_result.get("status", "UNKNOWN"),
                signal.get("insider_filing_id", 0),
                json.dumps(trade_plan)
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Trade logged for {signal['symbol']} - {signal['signal_type']}")
        except Exception as e:
            logger.error(f"Error logging trade: {str(e)}")


class InsiderTradingStrategy(TradingStrategy):
    """Trading strategy based on insider trading signals"""
    
    def __init__(self, broker_manager: BrokerManager, risk_profile: Dict[str, Any]):
        """Initialize insider trading strategy"""
        super().__init__(broker_manager, risk_profile)
    
    def execute(self, days_lookback: int = 14, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """Execute insider trading strategy"""
        try:
            # Check circuit breaker
            if not self._check_circuit_breaker(broker_name):
                logger.warning("Circuit breaker activated - no trades will be executed")
                return {
                    "status": "circuit_breaker",
                    "message": "Circuit breaker activated - trading halted",
                    "trades_executed": 0
                }
            
            # Get account value
            account_value = self._get_account_value(broker_name)
            if account_value <= 0:
                logger.error("Invalid account value")
                return {
                    "status": "error",
                    "message": "Invalid account value",
                    "trades_executed": 0
                }
            
            # Generate signals
            signals = self.signal_generator.generate_signals(self.risk_profile)
            if not signals:
                logger.info("No trading signals generated")
                return {
                    "status": "no_signals",
                    "message": "No trading signals generated",
                    "trades_executed": 0
                }
            
            # Execute trades based on signals
            executed_trades = []
            for signal in signals:
                # Check sector exposure
                if not self._check_sector_exposure(signal["symbol"], broker_name):
                    logger.warning(f"Skipping {signal['symbol']} - sector exposure limit reached")
                    continue
                
                # Get current market price
                market_data = self.broker_manager.get_market_data(
                    symbol=signal["symbol"],
                    timeframe="1D",
                    limit=1,
                    broker_name=broker_name
                )
                
                if not market_data:
                    logger.warning(f"No market data available for {signal['symbol']}")
                    continue
                
                # Get latest price
                latest_price = market_data[0].get("close", 0)
                if latest_price <= 0:
                    logger.warning(f"Invalid price for {signal['symbol']}")
                    continue
                
                # Calculate position size in dollars
                position_dollars = self._calculate_position_size(signal, account_value)
                
                # Calculate quantity
                quantity = position_dollars / latest_price
                
                # Round to appropriate precision
                if latest_price > 100:
                    quantity = round(quantity, 0)  # Whole shares for expensive stocks
                else:
                    quantity = round(quantity, 2)  # Allow fractional for cheaper stocks
                
                if quantity <= 0:
                    logger.warning(f"Invalid quantity calculated for {signal['symbol']}")
                    continue
                
                # Calculate stop loss and take profit
                stop_loss = self._calculate_stop_loss(signal, latest_price)
                take_profit = self._calculate_take_profit(signal, latest_price)
                
                # Prepare trade plan
                trade_plan = {
                    "symbol": signal["symbol"],
                    "signal_type": signal["signal_type"],
                    "confidence": signal.get("confidence", 0),
                    "quantity": quantity,
                    "entry_price": latest_price,
                    "stop_loss": stop_loss,
                    "take_profit": take_profit,
                    "risk_reward_ratio": abs((take_profit - latest_price) / (latest_price - stop_loss)) if signal["signal_type"] == "BUY" else abs((latest_price - take_profit) / (stop_loss - latest_price)),
                    "position_size_dollars": position_dollars,
                    "position_size_percent": position_dollars / account_value if account_value > 0 else 0,
                    "insider_name": signal.get("insider_name", ""),
                    "insider_title": signal.get("insider_title", ""),
                    "transaction_value": signal.get("transaction_value", 0),
                    "filing_date": signal.get("filing_date", ""),
                    "source_url": signal.get("source_url", "")
                }
                
                # Map signal type to order side
                side = "buy" if signal["signal_type"] == "BUY" else "sell"
                
                # Place order
                order_result = self.broker_manager.place_order(
                    symbol=signal["symbol"],
                    quantity=quantity,
                    side=side,
                    order_type="market",  # Use market orders for simplicity
                    broker_name=broker_name,
                    time_in_force="day"
                )
                
                # Log trade
                self._log_trade(signal, order_result, trade_plan)
                
                # Add to executed trades
                if "error" not in order_result:
                    executed_trades.append({
                        "symbol": signal["symbol"],
                        "side": side,
                        "quantity": quantity,
                        "price": latest_price,
                        "order_id": order_result.get("orderId", ""),
                        "status": order_result.get("status", ""),
                        "trade_plan": trade_plan
                    })
                
                # Sleep to avoid rate limits
                time.sleep(1)
            
            return {
                "status": "success",
                "message": f"Executed {len(executed_trades)} trades",
                "trades_executed": len(executed_trades),
                "trades": executed_trades
            }
        
        except Exception as e:
            logger.error(f"Error executing insider trading strategy: {str(e)}")
            return {
                "status": "error",
                "message": f"Error: {str(e)}",
                "trades_executed": 0
            }


class PortfolioManager:
    """Manages portfolio based on trading strategies and risk management"""
    
    def __init__(self, broker_manager: BrokerManager):
        """Initialize portfolio manager"""
        self.broker_manager = broker_manager
        self.db_path = SQLITE_DB_PATH
    
    def get_open_positions(self, broker_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get open positions with additional analytics"""
        try:
            # Get positions from broker
            positions = self.broker_manager.get_positions(broker_name)
            
            # Enhance with additional data
            enhanced_positions = []
            for position in positions:
                # Get trade info from database
                trade_info = self._get_trade_info(position.get("symbol", ""))
                
                # Add enhanced data
                enhanced_position = {
                    **position,
                    "trade_info": trade_info,
                    "unrealized_pl_percent": self._calculate_unrealized_pl_percent(position),
                    "days_held": self._calculate_days_held(position, trade_info)
                }
                
                enhanced_positions.append(enhanced_position)
            
            return enhanced_positions
        except Exception as e:
            logger.error(f"Error getting open positions: {str(e)}")
            return []
    
    def _get_trade_info(self, symbol: str) -> Dict[str, Any]:
        """Get trade info from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
            SELECT * FROM trades
            WHERE symbol = ?
            ORDER BY created_at DESC
            LIMIT 1
            ''', (symbol,))
            
            trade = cursor.fetchone()
            conn.close()
            
            if trade:
                trade_dict = dict(trade)
                if "trade_plan" in trade_dict and trade_dict["trade_plan"]:
                    try:
                        trade_dict["trade_plan"] = json.loads(trade_dict["trade_plan"])
                    except:
                        pass
                return trade_dict
            
            return {}
        except Exception as e:
            logger.error(f"Error getting trade info: {str(e)}")
            return {}
    
    def _calculate_unrealized_pl_percent(self, position: Dict[str, Any]) -> float:
        """Calculate unrealized P&L percentage"""
        try:
            # Different brokers have different position structures
            # We'll try to handle the most common ones
            
            # Alpaca style
            if "unrealized_pl_percent" in position:
                return float(position["unrealized_pl_percent"])
            
            # Calculate manually
            if "avg_entry_price" in position and "current_price" in position:
                entry = float(position["avg_entry_price"])
                current = float(position["current_price"])
                if entry > 0:
                    return (current - entry) / entry * 100
            
            # TD Ameritrade style
            if "averagePrice" in position and "marketValue" in position and "longQuantity" in position:
                entry = float(position["averagePrice"])
                quantity = float(position["longQuantity"])
                market_value = float(position["marketValue"])
                if entry > 0 and quantity > 0:
                    current = market_value / quantity
                    return (current - entry) / entry * 100
            
            return 0.0
        except Exception as e:
            logger.error(f"Error calculating unrealized P&L: {str(e)}")
            return 0.0
    
    def _calculate_days_held(self, position: Dict[str, Any], trade_info: Dict[str, Any]) -> int:
        """Calculate days position has been held"""
        try:
            if "created_at" in trade_info:
                created_str = trade_info["created_at"]
                if created_str:
                    created_date = datetime.strptime(created_str, "%Y-%m-%d %H:%M:%S")
                    days_held = (datetime.now() - created_date).days
                    return max(days_held, 0)
            
            return 0
        except Exception as e:
            logger.error(f"Error calculating days held: {str(e)}")
            return 0
    
    def manage_stop_losses(self, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """Check and manage stop losses for open positions"""
        try:
            positions = self.get_open_positions(broker_name)
            actions_taken = []
            
            for position in positions:
                symbol = position.get("symbol", "")
                if not symbol:
                    continue
                
                # Get trade info with stop loss
                trade_info = position.get("trade_info", {})
                trade_plan = trade_info.get("trade_plan", {})
                
                if not trade_plan:
                    continue
                
                stop_loss = trade_plan.get("stop_loss", 0)
                if stop_loss <= 0:
                    continue
                
                # Get current price
                market_data = self.broker_manager.get_market_data(
                    symbol=symbol,
                    timeframe="1Min",
                    limit=1,
                    broker_name=broker_name
                )
                
                if not market_data:
                    continue
                
                current_price = market_data[0].get("close", 0)
                if current_price <= 0:
                    continue
                
                # Check if stop loss triggered
                quantity = float(position.get("qty", position.get("longQuantity", 0)))
                side = position.get("side", "long")
                
                stop_triggered = False
                if side.lower() in ["long", "buy"] and current_price <= stop_loss:
                    stop_triggered = True
                elif side.lower() in ["short", "sell"] and current_price >= stop_loss:
                    stop_triggered = True
                
                if stop_triggered and quantity > 0:
                    # Place stop loss order
                    exit_side = "sell" if side.lower() in ["long", "buy"] else "buy"
                    
                    order_result = self.broker_manager.place_order(
                        symbol=symbol,
                        quantity=quantity,
                        side=exit_side,
                        order_type="market",
                        broker_name=broker_name,
                        time_in_force="day"
                    )
                    
                    actions_taken.append({
                        "symbol": symbol,
                        "action": "stop_loss",
                        "quantity": quantity,
                        "price": current_price,
                        "stop_loss": stop_loss,
                        "order_result": order_result
                    })
                    
                    # Log stop loss action
                    logger.info(f"Stop loss triggered for {symbol} at {current_price}")
                    
                    # Sleep to avoid rate limits
                    time.sleep(1)
            
            return {
                "status": "success",
                "actions_taken": actions_taken,
                "count": len(actions_taken)
            }
        except Exception as e:
            logger.error(f"Error managing stop losses: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "actions_taken": []
            }
    
    def manage_take_profits(self, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """Check and manage take profits for open positions"""
        try:
            positions = self.get_open_positions(broker_name)
            actions_taken = []
            
            for position in positions:
                symbol = position.get("symbol", "")
                if not symbol:
                    continue
                
                # Get trade info with take profit
                trade_info = position.get("trade_info", {})
                trade_plan = trade_info.get("trade_plan", {})
                
                if not trade_plan:
                    continue
                
                take_profit = trade_plan.get("take_profit", 0)
                if take_profit <= 0:
                    continue
                
                # Get current price
                market_data = self.broker_manager.get_market_data(
                    symbol=symbol,
                    timeframe="1Min",
                    limit=1,
                    broker_name=broker_name
                )
                
                if not market_data:
                    continue
                
                current_price = market_data[0].get("close", 0)
                if current_price <= 0:
                    continue
                
                # Check if take profit triggered
                quantity = float(position.get("qty", position.get("longQuantity", 0)))
                side = position.get("side", "long")
                
                profit_triggered = False
                if side.lower() in ["long", "buy"] and current_price >= take_profit:
                    profit_triggered = True
                elif side.lower() in ["short", "sell"] and current_price <= take_profit:
                    profit_triggered = True
                
                if profit_triggered and quantity > 0:
                    # Place take profit order
                    exit_side = "sell" if side.lower() in ["long", "buy"] else "buy"
                    
                    order_result = self.broker_manager.place_order(
                        symbol=symbol,
                        quantity=quantity,
                        side=exit_side,
                        order_type="market",
                        broker_name=broker_name,
                        time_in_force="day"
                    )
                    
                    actions_taken.append({
                        "symbol": symbol,
                        "action": "take_profit",
                        "quantity": quantity,
                        "price": current_price,
                        "take_profit": take_profit,
                        "order_result": order_result
                    })
                    
                    # Log take profit action
                    logger.info(f"Take profit triggered for {symbol} at {current_price}")
                    
                    # Sleep to avoid rate limits
                    time.sleep(1)
            
            return {
                "status": "success",
                "actions_taken": actions_taken,
                "count": len(actions_taken)
            }
        except Exception as e:
            logger.error(f"Error managing take profits: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "actions_taken": []
            }
    
    def get_portfolio_summary(self, broker_name: Optional[str] = None) -> Dict[str, Any]:
        """Get portfolio summary with risk metrics"""
        try:
            # Get account info
            account_info = self.broker_manager.get_account_info(broker_name)
            
            # Get positions
            positions = self.get_open_positions(broker_name)
            
            # Calculate metrics
            total_equity = 0
            total_market_value = 0
            total_cost_basis = 0
            total_unrealized_pl = 0
            position_count = len(positions)
            
            # Extract account value based on broker type
            if "account" in account_info:
                # Alpaca style
                total_equity = float(account_info["account"].get("equity", 0))
                buying_power = float(account_info["account"].get("buying_power", 0))
            elif "securitiesAccount" in account_info:
                # TD Ameritrade style
                balances = account_info["securitiesAccount"].get("currentBalances", {})
                total_equity = float(balances.get("liquidationValue", 0))
                buying_power = float(balances.get("buyingPower", 0))
            else:
                # Generic fallback
                total_equity = 0
                buying_power = 0
            
            # Calculate position metrics
            for position in positions:
                # Different brokers have different position structures
                if "market_value" in position:
                    # Alpaca style
                    market_value = float(position.get("market_value", 0))
                    cost_basis = float(position.get("cost_basis", 0))
                    unrealized_pl = float(position.get("unrealized_pl", 0))
                elif "marketValue" in position:
                    # TD Ameritrade style
                    market_value = float(position.get("marketValue", 0))
                    cost_basis = float(position.get("averagePrice", 0)) * float(position.get("longQuantity", 0))
                    unrealized_pl = market_value - cost_basis
                else:
                    # Generic fallback
                    market_value = 0
                    cost_basis = 0
                    unrealized_pl = 0
                
                total_market_value += market_value
                total_cost_basis += cost_basis
                total_unrealized_pl += unrealized_pl
            
            # Calculate cash position
            cash = total_equity - total_market_value
            
            # Calculate risk metrics
            max_drawdown = 0  # Would require historical data
            sharpe_ratio = 0  # Would require historical data
            
            # Get recent trades
            recent_trades = self._get_recent_trades(10)
            
            return {
                "total_equity": total_equity,
                "cash": cash,
                "buying_power": buying_power,
                "total_market_value": total_market_value,
                "total_cost_basis": total_cost_basis,
                "total_unrealized_pl": total_unrealized_pl,
                "unrealized_pl_percent": (total_unrealized_pl / total_cost_basis * 100) if total_cost_basis > 0 else 0,
                "position_count": position_count,
                "cash_allocation": (cash / total_equity * 100) if total_equity > 0 else 0,
                "equity_allocation": (total_market_value / total_equity * 100) if total_equity > 0 else 0,
                "max_drawdown": max_drawdown,
                "sharpe_ratio": sharpe_ratio,
                "recent_trades": recent_trades
            }
        except Exception as e:
            logger.error(f"Error getting portfolio summary: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _get_recent_trades(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent trades from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
            SELECT * FROM trades
            ORDER BY created_at DESC
            LIMIT ?
            ''', (limit,))
            
            trades = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            # Parse trade plans
            for trade in trades:
                if "trade_plan" in trade and trade["trade_plan"]:
                    try:
                        trade["trade_plan"] = json.dumps(trade["trade_plan"])
                    except:
                        pass
            
            return trades
        except Exception as e:
            logger.error(f"Error getting recent trades: {str(e)}")
            return []
