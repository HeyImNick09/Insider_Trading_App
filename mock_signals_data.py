"""
Mock signals data for testing the Signal Filtering API.
"""

# Mock signals database
MOCK_SIGNALS = [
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
    },
    {
        "date": "2025-08-31",
        "symbol": "AAPL",
        "signal_type": "Insider Sell",
        "direction": "SELL",
        "confidence": 0.82,
        "result": "Profitable",
        "pnl": 0.035,
        "sector": "Technology",
        "price": 195.50,
        "stop_loss": 205.00,
        "take_profit": 180.00,
        "risk_reward_ratio": 1.3,
        "position_size": 6000.00,
        "trade_recommended": True
    },
    {
        "date": "2025-08-30",
        "symbol": "MSFT",
        "signal_type": "Earnings Beat",
        "direction": "BUY",
        "confidence": 0.78,
        "result": "Profitable",
        "pnl": 0.045,
        "sector": "Technology",
        "price": 380.25,
        "stop_loss": 365.00,
        "take_profit": 400.00,
        "risk_reward_ratio": 1.4,
        "position_size": 5500.00,
        "trade_recommended": True
    }
]
