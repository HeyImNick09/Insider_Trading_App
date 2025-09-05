"""
Feature engineering module for machine learning models.
Extracts and transforms features from insider trading data.
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional, Union
from datetime import datetime, timedelta
from sqlalchemy import select, func, and_, or_, desc, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import InsiderTrade, Company, Insider, StockPrice, FilingForm
from app.schemas.ml import FeatureSet, FeatureImportance, TimeFrame


async def get_company_features(
    db: AsyncSession,
    company_id: int,
    start_date: datetime,
    end_date: datetime
) -> Dict[str, Any]:
    """
    Extract company-specific features
    
    Args:
        db: Database session
        company_id: ID of the company
        start_date: Start date for feature extraction
        end_date: End date for feature extraction
        
    Returns:
        Dictionary of company features
    """
    # Get company info
    company_query = select(Company).where(Company.id == company_id)
    company_result = await db.execute(company_query)
    company = company_result.scalars().first()
    
    if not company:
        return {}
    
    # Get insider trades for this company in the date range
    trades_query = select(InsiderTrade).where(
        and_(
            InsiderTrade.company_id == company_id,
            InsiderTrade.transaction_date >= start_date,
            InsiderTrade.transaction_date <= end_date
        )
    ).order_by(InsiderTrade.transaction_date)
    
    trades_result = await db.execute(trades_query)
    trades = trades_result.scalars().all()
    
    # Get stock prices for this company in the date range
    prices_query = select(StockPrice).where(
        and_(
            StockPrice.company_id == company_id,
            StockPrice.date >= start_date,
            StockPrice.date <= end_date
        )
    ).order_by(StockPrice.date)
    
    prices_result = await db.execute(prices_query)
    prices = prices_result.scalars().all()
    
    # Calculate features
    features = {
        "company_id": company_id,
        "ticker": company.ticker,
        "sector": company.sector,
        "market_cap": company.market_cap,
        "employees": company.employees,
    }
    
    # Trading volume features
    if trades:
        buy_trades = [t for t in trades if t.transaction_type.lower() in ('buy', 'purchase')]
        sell_trades = [t for t in trades if t.transaction_type.lower() in ('sell', 'sale')]
        
        features.update({
            "total_trades": len(trades),
            "buy_trades": len(buy_trades),
            "sell_trades": len(sell_trades),
            "buy_sell_ratio": len(buy_trades) / max(len(sell_trades), 1),
            "total_buy_value": sum(t.total_value for t in buy_trades),
            "total_sell_value": sum(t.total_value for t in sell_trades),
            "net_insider_value": sum(t.total_value for t in buy_trades) - sum(t.total_value for t in sell_trades),
            "avg_trade_value": sum(t.total_value for t in trades) / max(len(trades), 1),
            "max_trade_value": max((t.total_value for t in trades), default=0),
            "unique_insiders": len(set(t.insider_id for t in trades)),
        })
        
        # Executive vs non-executive trades
        exec_trades = [t for t in trades if t.is_director or t.is_officer or t.is_ten_percent_owner]
        non_exec_trades = [t for t in trades if not (t.is_director or t.is_officer or t.is_ten_percent_owner)]
        
        features.update({
            "executive_trades": len(exec_trades),
            "non_executive_trades": len(non_exec_trades),
            "executive_buy_trades": len([t for t in exec_trades if t.transaction_type.lower() in ('buy', 'purchase')]),
            "executive_sell_trades": len([t for t in exec_trades if t.transaction_type.lower() in ('sell', 'sale')]),
        })
        
        # Time-based features
        if len(trades) >= 2:
            trade_dates = [t.transaction_date for t in trades]
            date_diffs = [(trade_dates[i+1] - trade_dates[i]).days for i in range(len(trade_dates)-1)]
            
            features.update({
                "avg_days_between_trades": sum(date_diffs) / len(date_diffs) if date_diffs else 0,
                "max_days_between_trades": max(date_diffs) if date_diffs else 0,
                "min_days_between_trades": min(date_diffs) if date_diffs else 0,
                "trade_frequency": len(trades) / ((end_date - start_date).days + 1),
            })
    else:
        # No trades in the period
        features.update({
            "total_trades": 0,
            "buy_trades": 0,
            "sell_trades": 0,
            "buy_sell_ratio": 0,
            "total_buy_value": 0,
            "total_sell_value": 0,
            "net_insider_value": 0,
            "avg_trade_value": 0,
            "max_trade_value": 0,
            "unique_insiders": 0,
            "executive_trades": 0,
            "non_executive_trades": 0,
            "executive_buy_trades": 0,
            "executive_sell_trades": 0,
            "avg_days_between_trades": 0,
            "max_days_between_trades": 0,
            "min_days_between_trades": 0,
            "trade_frequency": 0,
        })
    
    # Stock price features
    if prices and len(prices) >= 2:
        # Calculate price changes and volatility
        price_values = [p.close for p in prices]
        price_changes = [price_values[i+1] / price_values[i] - 1 for i in range(len(price_values)-1)]
        
        features.update({
            "price_start": prices[0].close,
            "price_end": prices[-1].close,
            "price_min": min(p.close for p in prices),
            "price_max": max(p.close for p in prices),
            "price_change": (prices[-1].close / prices[0].close) - 1 if prices[0].close > 0 else 0,
            "price_volatility": np.std(price_changes) if price_changes else 0,
            "avg_volume": sum(p.volume for p in prices) / len(prices),
            "max_volume": max(p.volume for p in prices),
        })
        
        # Calculate moving averages if enough data points
        if len(prices) >= 5:
            ma5 = sum(prices[-5:]) / 5
            features["ma5"] = ma5
            features["price_to_ma5"] = prices[-1].close / ma5 if ma5 > 0 else 1
            
        if len(prices) >= 20:
            ma20 = sum(prices[-20:]) / 20
            features["ma20"] = ma20
            features["price_to_ma20"] = prices[-1].close / ma20 if ma20 > 0 else 1
            
        if len(prices) >= 50:
            ma50 = sum(prices[-50:]) / 50
            features["ma50"] = ma50
            features["price_to_ma50"] = prices[-1].close / ma50 if ma50 > 0 else 1
    else:
        # No price data or insufficient data points
        features.update({
            "price_start": 0,
            "price_end": 0,
            "price_min": 0,
            "price_max": 0,
            "price_change": 0,
            "price_volatility": 0,
            "avg_volume": 0,
            "max_volume": 0,
        })
    
    return features


async def get_insider_features(
    db: AsyncSession,
    insider_id: int,
    start_date: datetime,
    end_date: datetime
) -> Dict[str, Any]:
    """
    Extract insider-specific features
    
    Args:
        db: Database session
        insider_id: ID of the insider
        start_date: Start date for feature extraction
        end_date: End date for feature extraction
        
    Returns:
        Dictionary of insider features
    """
    # Get insider info
    insider_query = select(Insider).where(Insider.id == insider_id)
    insider_result = await db.execute(insider_query)
    insider = insider_result.scalars().first()
    
    if not insider:
        return {}
    
    # Get insider trades in the date range
    trades_query = select(InsiderTrade).where(
        and_(
            InsiderTrade.insider_id == insider_id,
            InsiderTrade.transaction_date >= start_date,
            InsiderTrade.transaction_date <= end_date
        )
    ).order_by(InsiderTrade.transaction_date)
    
    trades_result = await db.execute(trades_query)
    trades = trades_result.scalars().all()
    
    # Calculate features
    features = {
        "insider_id": insider_id,
        "name": insider.name,
        "is_officer": insider.is_officer,
        "is_director": insider.is_director,
        "is_ten_percent_owner": insider.is_ten_percent_owner,
    }
    
    if trades:
        buy_trades = [t for t in trades if t.transaction_type.lower() in ('buy', 'purchase')]
        sell_trades = [t for t in trades if t.transaction_type.lower() in ('sell', 'sale')]
        
        features.update({
            "total_trades": len(trades),
            "buy_trades": len(buy_trades),
            "sell_trades": len(sell_trades),
            "buy_sell_ratio": len(buy_trades) / max(len(sell_trades), 1),
            "total_buy_value": sum(t.total_value for t in buy_trades),
            "total_sell_value": sum(t.total_value for t in sell_trades),
            "net_trading_value": sum(t.total_value for t in buy_trades) - sum(t.total_value for t in sell_trades),
            "avg_trade_value": sum(t.total_value for t in trades) / max(len(trades), 1),
            "max_trade_value": max((t.total_value for t in trades), default=0),
            "unique_companies": len(set(t.company_id for t in trades)),
        })
        
        # Historical performance features
        # This requires additional data about stock performance after insider trades
        # We'll add a placeholder for now
        features["historical_accuracy"] = 0.5  # Placeholder
        
        # Time-based features
        if len(trades) >= 2:
            trade_dates = [t.transaction_date for t in trades]
            date_diffs = [(trade_dates[i+1] - trade_dates[i]).days for i in range(len(trade_dates)-1)]
            
            features.update({
                "avg_days_between_trades": sum(date_diffs) / len(date_diffs) if date_diffs else 0,
                "max_days_between_trades": max(date_diffs) if date_diffs else 0,
                "min_days_between_trades": min(date_diffs) if date_diffs else 0,
                "trade_frequency": len(trades) / ((end_date - start_date).days + 1),
            })
    else:
        # No trades in the period
        features.update({
            "total_trades": 0,
            "buy_trades": 0,
            "sell_trades": 0,
            "buy_sell_ratio": 0,
            "total_buy_value": 0,
            "total_sell_value": 0,
            "net_trading_value": 0,
            "avg_trade_value": 0,
            "max_trade_value": 0,
            "unique_companies": 0,
            "historical_accuracy": 0.5,  # Placeholder
            "avg_days_between_trades": 0,
            "max_days_between_trades": 0,
            "min_days_between_trades": 0,
            "trade_frequency": 0,
        })
    
    return features


async def extract_features_for_trade(
    db: AsyncSession,
    trade_id: int,
    lookback_days: int = 90,
    forward_days: int = 30
) -> Dict[str, Any]:
    """
    Extract features for a specific insider trade
    
    Args:
        db: Database session
        trade_id: ID of the insider trade
        lookback_days: Number of days to look back for historical features
        forward_days: Number of days to look forward for target variables
        
    Returns:
        Dictionary of features and target variables
    """
    # Get the trade
    trade_query = select(InsiderTrade).where(InsiderTrade.id == trade_id)
    trade_result = await db.execute(trade_query)
    trade = trade_result.scalars().first()
    
    if not trade:
        return {}
    
    # Define date ranges
    transaction_date = trade.transaction_date
    start_date = transaction_date - timedelta(days=lookback_days)
    end_date = transaction_date
    forward_end_date = transaction_date + timedelta(days=forward_days)
    
    # Get company and insider features
    company_features = await get_company_features(
        db=db,
        company_id=trade.company_id,
        start_date=start_date,
        end_date=end_date
    )
    
    insider_features = await get_insider_features(
        db=db,
        insider_id=trade.insider_id,
        start_date=start_date,
        end_date=end_date
    )
    
    # Get stock prices for forward-looking target variables
    prices_query = select(StockPrice).where(
        and_(
            StockPrice.company_id == trade.company_id,
            StockPrice.date >= transaction_date,
            StockPrice.date <= forward_end_date
        )
    ).order_by(StockPrice.date)
    
    prices_result = await db.execute(prices_query)
    prices = prices_result.scalars().all()
    
    # Calculate target variables
    target_variables = {}
    if prices and len(prices) >= 2:
        initial_price = prices[0].close
        
        # Calculate returns for different time periods
        for days in [1, 3, 5, 10, 15, 30]:
            target_key = f"return_{days}d"
            target_variables[target_key] = 0  # Default value
            
            # Find the price closest to the target day
            for price in prices:
                days_diff = (price.date - transaction_date).days
                if days_diff >= days:
                    if initial_price > 0:
                        target_variables[target_key] = (price.close / initial_price) - 1
                    break
    
    # Combine all features
    features = {
        "trade_id": trade_id,
        "transaction_date": transaction_date.isoformat(),
        "transaction_type": trade.transaction_type,
        "shares_traded": trade.shares_traded,
        "price_per_share": trade.price_per_share,
        "total_value": trade.total_value,
        "is_director": trade.is_director,
        "is_officer": trade.is_officer,
        "is_ten_percent_owner": trade.is_ten_percent_owner,
    }
    
    # Add prefixes to avoid name collisions
    company_features_prefixed = {f"company_{k}": v for k, v in company_features.items() if k != "company_id"}
    insider_features_prefixed = {f"insider_{k}": v for k, v in insider_features.items() if k != "insider_id"}
    
    # Merge all features
    features.update(company_features_prefixed)
    features.update(insider_features_prefixed)
    features.update(target_variables)
    
    return features


async def create_feature_dataset(
    db: AsyncSession,
    start_date: datetime,
    end_date: datetime,
    min_trade_value: float = 10000.0,
    max_trades: int = 1000,
    include_target: bool = True,
    forward_days: int = 30,
    lookback_days: int = 90
) -> pd.DataFrame:
    """
    Create a dataset of features for machine learning models
    
    Args:
        db: Database session
        start_date: Start date for trades to include
        end_date: End date for trades to include
        min_trade_value: Minimum trade value to include
        max_trades: Maximum number of trades to include
        include_target: Whether to include target variables
        forward_days: Number of days to look forward for target variables
        lookback_days: Number of days to look back for historical features
        
    Returns:
        Pandas DataFrame with features
    """
    # Get trades in the date range
    trades_query = select(InsiderTrade).where(
        and_(
            InsiderTrade.transaction_date >= start_date,
            InsiderTrade.transaction_date <= end_date,
            InsiderTrade.total_value >= min_trade_value
        )
    ).order_by(desc(InsiderTrade.total_value)).limit(max_trades)
    
    trades_result = await db.execute(trades_query)
    trades = trades_result.scalars().all()
    
    if not trades:
        return pd.DataFrame()
    
    # Extract features for each trade
    all_features = []
    for trade in trades:
        features = await extract_features_for_trade(
            db=db,
            trade_id=trade.id,
            lookback_days=lookback_days,
            forward_days=forward_days if include_target else 0
        )
        all_features.append(features)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_features)
    
    return df


async def get_feature_importances(
    db: AsyncSession,
    model_name: str = "default",
    timeframe: TimeFrame = TimeFrame.MEDIUM
) -> List[FeatureImportance]:
    """
    Get feature importances for a specific model
    
    Args:
        db: Database session
        model_name: Name of the model
        timeframe: Timeframe for the model
        
    Returns:
        List of feature importances
    """
    # This would normally come from a trained model
    # For now, we'll return a placeholder with some reasonable values
    
    # These would be the actual feature importances from a trained model
    importances = [
        FeatureImportance(feature="insider_net_trading_value", importance=0.15),
        FeatureImportance(feature="company_buy_sell_ratio", importance=0.12),
        FeatureImportance(feature="insider_is_officer", importance=0.10),
        FeatureImportance(feature="company_price_volatility", importance=0.09),
        FeatureImportance(feature="total_value", importance=0.08),
        FeatureImportance(feature="company_sector", importance=0.07),
        FeatureImportance(feature="insider_historical_accuracy", importance=0.07),
        FeatureImportance(feature="company_market_cap", importance=0.06),
        FeatureImportance(feature="company_trade_frequency", importance=0.05),
        FeatureImportance(feature="insider_unique_companies", importance=0.04),
        FeatureImportance(feature="transaction_type", importance=0.04),
        FeatureImportance(feature="company_price_to_ma20", importance=0.04),
        FeatureImportance(feature="company_executive_buy_trades", importance=0.03),
        FeatureImportance(feature="insider_avg_trade_value", importance=0.03),
        FeatureImportance(feature="shares_traded", importance=0.03),
    ]
    
    return importances
