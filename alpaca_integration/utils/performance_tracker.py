"""
PerformanceTracker class for analyzing trading results.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple

import pandas as pd
import numpy as np

from ..connectors.alpaca_connector import AlpacaConnector
from ..config import settings

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """
    Tracks and analyzes trading performance with comprehensive metrics.
    Provides detailed analytics on portfolio performance, signal accuracy,
    and risk-adjusted returns.
    """
    
    def __init__(self, alpaca_connector: AlpacaConnector):
        """
        Initialize performance tracker
        
        Args:
            alpaca_connector: Alpaca API connector
        """
        self.alpaca = alpaca_connector
        logger.info("Initialized performance tracker")
    
    def get_portfolio_performance(
        self,
        period: str = '1M',
        timeframe: str = '1D'
    ) -> Dict[str, Any]:
        """
        Get portfolio performance metrics
        
        Args:
            period: Time period ('1D', '1W', '1M', '3M', '1A')
            timeframe: Time granularity ('1Min', '5Min', '15Min', '1H', '1D')
            
        Returns:
            Dictionary with performance metrics
        """
        try:
            # Get portfolio history
            history = self.alpaca.get_portfolio_history(period=period, timeframe=timeframe)
            
            # Calculate metrics
            equity = history['equity']
            timestamps = history['timestamp']
            
            if not equity or len(equity) < 2:
                return {
                    'total_return': 0.0,
                    'daily_return': 0.0,
                    'sharpe_ratio': 0.0,
                    'max_drawdown': 0.0,
                    'win_rate': 0.0,
                    'equity': [],
                    'timestamps': []
                }
            
            # Calculate returns
            equity_series = pd.Series(equity)
            returns = equity_series.pct_change().dropna()
            
            # Calculate metrics
            total_return = (equity[-1] / equity[0] - 1) * 100
            daily_return = returns.mean() * 100
            
            # Calculate annualized return
            days = len(returns)
            annualized_return = ((1 + (total_return / 100)) ** (365 / days) - 1) * 100 if days > 0 else 0
            
            # Calculate volatility (annualized)
            volatility = returns.std() * np.sqrt(252) * 100 if len(returns) > 0 else 0
            
            # Calculate Sharpe ratio (assuming risk-free rate of 0)
            sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
            
            # Calculate Sortino ratio (downside risk only)
            downside_returns = returns[returns < 0]
            sortino_ratio = returns.mean() / downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 and downside_returns.std() > 0 else 0
            
            # Calculate drawdown
            peak = equity_series.cummax()
            drawdown = (equity_series - peak) / peak
            max_drawdown = abs(drawdown.min()) * 100
            
            # Calculate win rate from closed positions
            closed_positions = self._get_closed_positions()
            if closed_positions:
                win_count = sum(1 for p in closed_positions if p['profit_loss'] > 0)
                win_rate = (win_count / len(closed_positions)) * 100
            else:
                win_rate = 0.0
            
            # Calculate profit factor
            if closed_positions:
                gross_profit = sum(p['profit_loss'] for p in closed_positions if p['profit_loss'] > 0)
                gross_loss = abs(sum(p['profit_loss'] for p in closed_positions if p['profit_loss'] < 0))
                profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
            else:
                profit_factor = 0.0
            
            # Calculate average trade metrics
            if closed_positions:
                avg_profit = sum(p['profit_loss'] for p in closed_positions if p['profit_loss'] > 0) / win_count if win_count > 0 else 0
                avg_loss = sum(p['profit_loss'] for p in closed_positions if p['profit_loss'] < 0) / (len(closed_positions) - win_count) if len(closed_positions) - win_count > 0 else 0
                avg_profit_loss_ratio = abs(avg_profit / avg_loss) if avg_loss != 0 else float('inf')
            else:
                avg_profit = 0.0
                avg_loss = 0.0
                avg_profit_loss_ratio = 0.0
            
            return {
                'total_return': round(total_return, 2),
                'daily_return': round(daily_return, 2),
                'annualized_return': round(annualized_return, 2),
                'volatility': round(volatility, 2),
                'sharpe_ratio': round(sharpe_ratio, 2),
                'sortino_ratio': round(sortino_ratio, 2),
                'max_drawdown': round(max_drawdown, 2),
                'win_rate': round(win_rate, 2),
                'profit_factor': round(profit_factor, 2),
                'avg_profit': round(avg_profit, 2),
                'avg_loss': round(avg_loss, 2),
                'avg_profit_loss_ratio': round(avg_profit_loss_ratio, 2),
                'equity': equity,
                'timestamps': timestamps
            }
        except Exception as e:
            logger.error(f"Error getting portfolio performance: {e}")
            return {
                'total_return': 0.0,
                'daily_return': 0.0,
                'annualized_return': 0.0,
                'volatility': 0.0,
                'sharpe_ratio': 0.0,
                'sortino_ratio': 0.0,
                'max_drawdown': 0.0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'avg_profit': 0.0,
                'avg_loss': 0.0,
                'avg_profit_loss_ratio': 0.0,
                'equity': [],
                'timestamps': []
            }
    
    def get_position_performance(self) -> List[Dict[str, Any]]:
        """
        Get performance metrics for current positions
        
        Returns:
            List of position dictionaries with performance metrics
        """
        try:
            positions = self.alpaca.get_positions()
            
            # Enhance position data with additional metrics
            for position in positions:
                # Calculate holding period
                # In a real implementation, you'd get the actual purchase date
                position['holding_days'] = 1
                
                # Calculate daily return
                if position['lastday_price'] > 0:
                    position['daily_return'] = (position['current_price'] / position['lastday_price'] - 1) * 100
                else:
                    position['daily_return'] = 0.0
                
                # Calculate risk metrics
                position['risk_reward_ratio'] = 0.0  # Would be calculated based on stop loss and take profit
                position['max_drawdown'] = 0.0  # Would be calculated based on historical data
                
                # Calculate position weight
                account = self.alpaca.get_account()
                portfolio_value = float(account['portfolio_value'])
                position['weight'] = float(position['market_value']) / portfolio_value * 100 if portfolio_value > 0 else 0
            
            return positions
        except Exception as e:
            logger.error(f"Error getting position performance: {e}")
            return []
    
    def get_signal_performance(self) -> Dict[str, Any]:
        """
        Get performance metrics by signal type
        
        Returns:
            Dictionary with performance metrics by signal type
        """
        # This would be implemented to calculate performance by signal type
        # For now, return placeholder data
        return {
            'Insider Buy': {
                'count': 10,
                'win_rate': 80.0,
                'avg_return': 3.5,
                'max_return': 12.0,
                'min_return': -2.0,
                'sharpe_ratio': 1.8,
                'profit_factor': 4.2
            },
            'Earnings Beat': {
                'count': 8,
                'win_rate': 75.0,
                'avg_return': 2.8,
                'max_return': 8.0,
                'min_return': -1.5,
                'sharpe_ratio': 1.6,
                'profit_factor': 3.8
            },
            'Analyst Upgrade': {
                'count': 5,
                'win_rate': 60.0,
                'avg_return': 1.9,
                'max_return': 5.0,
                'min_return': -2.5,
                'sharpe_ratio': 1.2,
                'profit_factor': 2.5
            }
        }
    
    def get_daily_performance(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get daily performance metrics
        
        Args:
            days: Number of days to include
            
        Returns:
            List of daily performance dictionaries
        """
        try:
            # Get portfolio history
            history = self.alpaca.get_portfolio_history(period=f"{days}D", timeframe="1D")
            
            if not history or 'equity' not in history or len(history['equity']) < 2:
                return []
            
            # Calculate daily metrics
            equity = history['equity']
            timestamps = history['timestamp']
            
            daily_performance = []
            for i in range(1, len(equity)):
                daily_return = (equity[i] / equity[i-1] - 1) * 100
                
                daily_performance.append({
                    'date': datetime.fromtimestamp(timestamps[i]).strftime('%Y-%m-%d'),
                    'equity': equity[i],
                    'daily_return': round(daily_return, 2),
                    'cumulative_return': round((equity[i] / equity[0] - 1) * 100, 2)
                })
            
            return daily_performance
        except Exception as e:
            logger.error(f"Error getting daily performance: {e}")
            return []
    
    def get_trade_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get trade history
        
        Args:
            limit: Maximum number of trades to return
            
        Returns:
            List of trade dictionaries
        """
        # This would be implemented to fetch trade history from your database
        # For now, return placeholder data
        return [
            {
                'id': '1',
                'symbol': 'AAPL',
                'side': 'buy',
                'qty': 10,
                'entry_price': 150.25,
                'exit_price': 165.75,
                'entry_time': '2023-06-01T10:30:00Z',
                'exit_time': '2023-06-05T14:45:00Z',
                'profit_loss': 155.00,
                'profit_loss_pct': 10.32,
                'signal_type': 'Insider Buy',
                'confidence': 0.85,
                'holding_period_days': 4
            },
            {
                'id': '2',
                'symbol': 'MSFT',
                'side': 'buy',
                'qty': 5,
                'entry_price': 320.50,
                'exit_price': 345.25,
                'entry_time': '2023-06-02T09:45:00Z',
                'exit_time': '2023-06-07T15:30:00Z',
                'profit_loss': 123.75,
                'profit_loss_pct': 7.72,
                'signal_type': 'Earnings Beat',
                'confidence': 0.78,
                'holding_period_days': 5
            },
            {
                'id': '3',
                'symbol': 'GOOGL',
                'side': 'buy',
                'qty': 8,
                'entry_price': 125.75,
                'exit_price': 120.50,
                'entry_time': '2023-06-03T11:15:00Z',
                'exit_time': '2023-06-06T10:00:00Z',
                'profit_loss': -42.00,
                'profit_loss_pct': -4.17,
                'signal_type': 'Analyst Upgrade',
                'confidence': 0.65,
                'holding_period_days': 3
            }
        ]
    
    def _get_closed_positions(self) -> List[Dict[str, Any]]:
        """
        Get closed positions
        
        Returns:
            List of closed position dictionaries
        """
        # This would be implemented to fetch closed positions from your database
        # For now, return placeholder data
        return [
            {'symbol': 'AAPL', 'profit_loss': 120.50, 'profit_loss_pct': 8.25, 'signal_type': 'Insider Buy'},
            {'symbol': 'MSFT', 'profit_loss': 85.20, 'profit_loss_pct': 5.30, 'signal_type': 'Earnings Beat'},
            {'symbol': 'GOOGL', 'profit_loss': -45.30, 'profit_loss_pct': -3.75, 'signal_type': 'Analyst Upgrade'},
            {'symbol': 'AMZN', 'profit_loss': 210.75, 'profit_loss_pct': 12.40, 'signal_type': 'Insider Buy'}
        ]
    
    def get_performance_by_sector(self) -> Dict[str, Any]:
        """
        Get performance metrics by sector
        
        Returns:
            Dictionary with performance metrics by sector
        """
        # This would be implemented to calculate performance by sector
        # For now, return placeholder data
        return {
            'Technology': {
                'count': 12,
                'win_rate': 75.0,
                'avg_return': 3.2,
                'total_profit_loss': 580.25,
                'weight': 35.0
            },
            'Healthcare': {
                'count': 8,
                'win_rate': 62.5,
                'avg_return': 2.1,
                'total_profit_loss': 320.50,
                'weight': 20.0
            },
            'Consumer Discretionary': {
                'count': 6,
                'win_rate': 83.3,
                'avg_return': 4.5,
                'total_profit_loss': 450.75,
                'weight': 15.0
            },
            'Financials': {
                'count': 5,
                'win_rate': 60.0,
                'avg_return': 1.8,
                'total_profit_loss': 180.30,
                'weight': 12.0
            },
            'Communication Services': {
                'count': 4,
                'win_rate': 50.0,
                'avg_return': 1.2,
                'total_profit_loss': 95.40,
                'weight': 10.0
            }
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive performance summary
        
        Returns:
            Dictionary with performance summary
        """
        try:
            # Get portfolio performance
            portfolio = self.get_portfolio_performance()
            
            # Get position performance
            positions = self.get_position_performance()
            
            # Get signal performance
            signals = self.get_signal_performance()
            
            # Get sector performance
            sectors = self.get_performance_by_sector()
            
            # Calculate additional metrics
            open_positions_count = len(positions)
            total_positions_value = sum(float(p['market_value']) for p in positions) if positions else 0
            
            # Get account information
            account = self.alpaca.get_account()
            cash = float(account['cash'])
            portfolio_value = float(account['portfolio_value'])
            
            # Calculate cash allocation
            cash_allocation = cash / portfolio_value * 100 if portfolio_value > 0 else 0
            
            return {
                'portfolio': portfolio,
                'open_positions_count': open_positions_count,
                'total_positions_value': total_positions_value,
                'cash': cash,
                'cash_allocation': cash_allocation,
                'top_performing_signals': self._get_top_performing_signals(signals),
                'top_performing_sectors': self._get_top_performing_sectors(sectors),
                'recent_trades': self.get_trade_history(limit=5)
            }
        except Exception as e:
            logger.error(f"Error getting performance summary: {e}")
            return {}
    
    def _get_top_performing_signals(self, signals: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get top performing signals
        
        Args:
            signals: Signal performance dictionary
            
        Returns:
            List of top performing signals
        """
        signal_list = []
        for signal_type, metrics in signals.items():
            signal_list.append({
                'signal_type': signal_type,
                'win_rate': metrics['win_rate'],
                'avg_return': metrics['avg_return'],
                'count': metrics['count']
            })
        
        # Sort by average return
        signal_list.sort(key=lambda x: x['avg_return'], reverse=True)
        
        return signal_list[:3]  # Return top 3
    
    def _get_top_performing_sectors(self, sectors: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get top performing sectors
        
        Args:
            sectors: Sector performance dictionary
            
        Returns:
            List of top performing sectors
        """
        sector_list = []
        for sector, metrics in sectors.items():
            sector_list.append({
                'sector': sector,
                'win_rate': metrics['win_rate'],
                'avg_return': metrics['avg_return'],
                'count': metrics['count'],
                'weight': metrics['weight']
            })
        
        # Sort by average return
        sector_list.sort(key=lambda x: x['avg_return'], reverse=True)
        
        return sector_list[:3]  # Return top 3
