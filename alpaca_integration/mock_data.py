"""
Mock data for Alpaca API responses.

This module provides mock data for Alpaca API responses for testing purposes.
"""

# Mock account data
MOCK_ACCOUNT = {
    'id': 'mock_account_id',
    'cash': 10000.0,
    'portfolio_value': 15000.0,
    'equity': 15000.0,
    'buying_power': 20000.0,
    'status': 'ACTIVE',
    'trading_blocked': False,
    'transfers_blocked': False,
    'account_blocked': False,
    'created_at': '2023-01-01T00:00:00Z',
    'shorting_enabled': True,
    'long_market_value': 5000.0,
    'short_market_value': 0.0,
    'equity_change_today': 500.0,
    'equity_change_pct': 0.0344827586,
    'initial_margin': 0.0,
    'maintenance_margin': 0.0,
    'last_equity': 14500.0,
    'multiplier': 1.0,
    'daytrading_buying_power': 40000.0,
    'regt_buying_power': 20000.0
}

# Mock positions data
MOCK_POSITIONS = [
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
    },
    {
        'symbol': 'MSFT',
        'qty': 5.0,
        'avg_entry_price': 280.0,
        'market_value': 1500.0,
        'cost_basis': 1400.0,
        'unrealized_pl': 100.0,
        'unrealized_plpc': 0.0714,
        'current_price': 300.0,
        'lastday_price': 290.0,
        'change_today': 0.0345,
        'side': 'long'
    },
    {
        'symbol': 'GOOGL',
        'qty': 3.0,
        'avg_entry_price': 2500.0,
        'market_value': 7800.0,
        'cost_basis': 7500.0,
        'unrealized_pl': 300.0,
        'unrealized_plpc': 0.04,
        'current_price': 2600.0,
        'lastday_price': 2550.0,
        'change_today': 0.0196,
        'side': 'long'
    }
]

# Mock orders data
MOCK_ORDERS = [
    {
        'id': 'mock_order_id_1',
        'client_order_id': 'mock_client_order_id_1',
        'symbol': 'NVDA',
        'qty': 2.0,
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
    },
    {
        'id': 'mock_order_id_2',
        'client_order_id': 'mock_client_order_id_2',
        'symbol': 'AMZN',
        'qty': 1.0,
        'filled_qty': 1.0,
        'side': 'buy',
        'type': 'market',
        'status': 'filled',
        'created_at': '2023-01-01T00:00:00Z',
        'updated_at': '2023-01-01T00:01:00Z',
        'submitted_at': '2023-01-01T00:00:00Z',
        'filled_at': '2023-01-01T00:01:00Z',
        'limit_price': None,
        'stop_price': None,
        'filled_avg_price': 3200.0
    }
]

# Mock performance data
MOCK_PERFORMANCE = {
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

# Mock auto trading status
MOCK_AUTO_TRADING_STATUS = {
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

# Mock clock data
MOCK_CLOCK = {
    'is_open': True,
    'next_open': '2023-01-02T09:30:00Z',
    'next_close': '2023-01-01T16:00:00Z',
    'timestamp': '2023-01-01T12:00:00Z'
}

# Mock signals data
MOCK_SIGNALS = [
    {
        'id': 'mock_signal_id_1',
        'symbol': 'NVDA',
        'company_name': 'NVIDIA Corporation',
        'signal_type': 'Insider Buy',
        'direction': 'buy',
        'confidence': 0.85,
        'generated_at': '2023-01-01T10:00:00Z',
        'source': 'SEC Form 4',
        'description': 'CFO purchased 5,000 shares'
    },
    {
        'id': 'mock_signal_id_2',
        'symbol': 'AMZN',
        'company_name': 'Amazon.com, Inc.',
        'signal_type': 'Earnings Beat',
        'direction': 'buy',
        'confidence': 0.75,
        'generated_at': '2023-01-01T09:00:00Z',
        'source': 'Earnings Report',
        'description': 'Q4 earnings exceeded expectations by 15%'
    }
]
