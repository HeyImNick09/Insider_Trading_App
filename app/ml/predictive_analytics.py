"""
Predictive analytics module for insider trading patterns
"""
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple

from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, mean_squared_error

from app.db.models import InsiderTrade, Company, Insider, Filing, StockPrice
from app.core.config import settings
from app.services.cache import CacheService

logger = logging.getLogger(__name__)


class PredictiveAnalyticsService:
    """
    Service for predictive analytics on insider trading patterns
    """
    def __init__(self, cache_service: CacheService = None):
        """
        Initialize the predictive analytics service
        
        Args:
            cache_service: Optional cache service for caching predictions
        """
        self.cache_service = cache_service
        self.classification_model = None
        self.regression_model = None
        self.feature_columns = None
        self.target_column = None
        self.scaler = None
        self.last_training_date = None
        
    async def train_models(self, db: AsyncSession) -> bool:
        """
        Train the predictive models using historical insider trading data
        
        Args:
            db: Database session
            
        Returns:
            bool: True if training was successful, False otherwise
        """
        try:
            # Get training data
            data = await self._get_training_data(db)
            if not data or len(data) < 100:
                logger.warning("Insufficient data for training models")
                return False
                
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Train classification model (predict if stock will go up/down)
            await self._train_classification_model(df)
            
            # Train regression model (predict percentage change)
            await self._train_regression_model(df)
            
            self.last_training_date = datetime.utcnow()
            logger.info("Successfully trained predictive models")
            return True
            
        except Exception as e:
            logger.error(f"Error training predictive models: {str(e)}")
            return False
            
    async def _train_classification_model(self, df: pd.DataFrame) -> None:
        """
        Train a classification model to predict if a stock will go up or down
        after insider trading activity
        
        Args:
            df: DataFrame with training data
        """
        # Create target variable (1 if stock went up, 0 if down)
        df['target'] = (df['price_change_pct'] > 0).astype(int)
        
        # Define features
        feature_cols = [
            'total_value', 'shares_traded', 'price_per_share',
            'days_since_last_trade', 'insider_trade_frequency',
            'company_size', 'sector_encoded', 'transaction_type_encoded',
            'insider_title_encoded', 'market_cap', 'pe_ratio'
        ]
        
        # Filter columns that exist in the dataframe
        self.feature_columns = [col for col in feature_cols if col in df.columns]
        self.target_column = 'target'
        
        # Split data
        X = df[self.feature_columns]
        y = df[self.target_column]
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Create and train model
        self.classification_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=10,
            random_state=42
        )
        
        self.classification_model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.classification_model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        logger.info(f"Classification model metrics - Accuracy: {accuracy:.4f}, Precision: {precision:.4f}, Recall: {recall:.4f}, F1: {f1:.4f}")
        
    async def _train_regression_model(self, df: pd.DataFrame) -> None:
        """
        Train a regression model to predict the percentage change in stock price
        after insider trading activity
        
        Args:
            df: DataFrame with training data
        """
        # Define features and target
        feature_cols = [
            'total_value', 'shares_traded', 'price_per_share',
            'days_since_last_trade', 'insider_trade_frequency',
            'company_size', 'sector_encoded', 'transaction_type_encoded',
            'insider_title_encoded', 'market_cap', 'pe_ratio'
        ]
        
        # Filter columns that exist in the dataframe
        self.feature_columns = [col for col in feature_cols if col in df.columns]
        self.target_column = 'price_change_pct'
        
        # Split data
        X = df[self.feature_columns]
        y = df[self.target_column]
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Create and train model
        self.regression_model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            random_state=42
        )
        
        self.regression_model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.regression_model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        
        logger.info(f"Regression model metrics - RMSE: {rmse:.4f}")
        
    async def _get_training_data(self, db: AsyncSession) -> List[Dict[str, Any]]:
        """
        Get training data from the database
        
        Args:
            db: Database session
            
        Returns:
            List of dictionaries with training data
        """
        # Get insider trades with related data
        query = (
            select(InsiderTrade)
            .options(
                joinedload(InsiderTrade.company),
                joinedload(InsiderTrade.insider),
                joinedload(InsiderTrade.filing)
            )
            .order_by(desc(InsiderTrade.transaction_date))
            .limit(10000)  # Limit to recent trades
        )
        
        result = await db.execute(query)
        trades = result.scalars().all()
        
        # Process trades into training data
        training_data = []
        
        for trade in trades:
            # Skip trades without necessary data
            if not trade.company or not trade.transaction_date or not trade.total_value:
                continue
                
            # Get stock price data for this trade
            price_data = await self._get_stock_price_data(
                db, 
                trade.company.ticker, 
                trade.transaction_date
            )
            
            if not price_data:
                continue
                
            # Calculate features
            days_since_last_trade = await self._get_days_since_last_trade(
                db, 
                trade.company_id, 
                trade.insider_id, 
                trade.transaction_date
            )
            
            insider_trade_frequency = await self._get_insider_trade_frequency(
                db, 
                trade.insider_id
            )
            
            # Create training example
            example = {
                'trade_id': trade.id,
                'company_id': trade.company_id,
                'insider_id': trade.insider_id,
                'transaction_date': trade.transaction_date,
                'transaction_type_encoded': 1 if trade.transaction_type == 'P' else 0,
                'total_value': float(trade.total_value),
                'shares_traded': trade.shares_traded,
                'price_per_share': float(trade.price_per_share) if trade.price_per_share else 0.0,
                'days_since_last_trade': days_since_last_trade,
                'insider_trade_frequency': insider_trade_frequency,
                'company_size': self._encode_company_size(trade.company.market_cap),
                'sector_encoded': self._encode_sector(trade.company.sector),
                'insider_title_encoded': self._encode_insider_title(trade.insider.title if hasattr(trade.insider, 'title') else None),
                'market_cap': float(trade.company.market_cap) if hasattr(trade.company, 'market_cap') else 0.0,
                'pe_ratio': float(trade.company.pe_ratio) if hasattr(trade.company, 'pe_ratio') else 0.0,
                'price_change_pct': price_data['price_change_pct'],
                'price_change_1d': price_data['price_change_1d'],
                'price_change_5d': price_data['price_change_5d'],
                'price_change_30d': price_data['price_change_30d'],
            }
            
            training_data.append(example)
            
        return training_data
        
    async def _get_stock_price_data(
        self, 
        db: AsyncSession, 
        ticker: str, 
        transaction_date: datetime
    ) -> Optional[Dict[str, float]]:
        """
        Get stock price data for a ticker around a transaction date
        
        Args:
            db: Database session
            ticker: Stock ticker
            transaction_date: Date of the transaction
            
        Returns:
            Dictionary with price change data
        """
        # Get price on transaction date
        transaction_price_query = (
            select(StockPrice)
            .where(
                and_(
                    StockPrice.ticker == ticker,
                    StockPrice.date <= transaction_date
                )
            )
            .order_by(desc(StockPrice.date))
            .limit(1)
        )
        
        transaction_price_result = await db.execute(transaction_price_query)
        transaction_price_row = transaction_price_result.scalars().first()
        
        if not transaction_price_row:
            return None
            
        transaction_price = transaction_price_row.close_price
        
        # Get price 1 day after
        next_day = transaction_date + timedelta(days=1)
        next_day_query = (
            select(StockPrice)
            .where(
                and_(
                    StockPrice.ticker == ticker,
                    StockPrice.date >= next_day
                )
            )
            .order_by(StockPrice.date)
            .limit(1)
        )
        
        next_day_result = await db.execute(next_day_query)
        next_day_row = next_day_result.scalars().first()
        
        # Get price 5 days after
        day_5 = transaction_date + timedelta(days=5)
        day_5_query = (
            select(StockPrice)
            .where(
                and_(
                    StockPrice.ticker == ticker,
                    StockPrice.date >= day_5
                )
            )
            .order_by(StockPrice.date)
            .limit(1)
        )
        
        day_5_result = await db.execute(day_5_query)
        day_5_row = day_5_result.scalars().first()
        
        # Get price 30 days after
        day_30 = transaction_date + timedelta(days=30)
        day_30_query = (
            select(StockPrice)
            .where(
                and_(
                    StockPrice.ticker == ticker,
                    StockPrice.date >= day_30
                )
            )
            .order_by(StockPrice.date)
            .limit(1)
        )
        
        day_30_result = await db.execute(day_30_query)
        day_30_row = day_30_result.scalars().first()
        
        # Calculate price changes
        price_change_1d = ((next_day_row.close_price / transaction_price) - 1) * 100 if next_day_row else None
        price_change_5d = ((day_5_row.close_price / transaction_price) - 1) * 100 if day_5_row else None
        price_change_30d = ((day_30_row.close_price / transaction_price) - 1) * 100 if day_30_row else None
        
        # Use 30-day change as the target if available, otherwise use the longest available timeframe
        if price_change_30d is not None:
            price_change_pct = price_change_30d
        elif price_change_5d is not None:
            price_change_pct = price_change_5d
        elif price_change_1d is not None:
            price_change_pct = price_change_1d
        else:
            return None
            
        return {
            'price_change_pct': price_change_pct,
            'price_change_1d': price_change_1d if price_change_1d is not None else 0.0,
            'price_change_5d': price_change_5d if price_change_5d is not None else 0.0,
            'price_change_30d': price_change_30d if price_change_30d is not None else 0.0,
        }
        
    async def _get_days_since_last_trade(
        self, 
        db: AsyncSession, 
        company_id: int, 
        insider_id: int, 
        transaction_date: datetime
    ) -> int:
        """
        Get days since last trade by the same insider at the same company
        
        Args:
            db: Database session
            company_id: Company ID
            insider_id: Insider ID
            transaction_date: Date of the current transaction
            
        Returns:
            Number of days since last trade, or 365 if no previous trade
        """
        query = (
            select(InsiderTrade.transaction_date)
            .where(
                and_(
                    InsiderTrade.company_id == company_id,
                    InsiderTrade.insider_id == insider_id,
                    InsiderTrade.transaction_date < transaction_date
                )
            )
            .order_by(desc(InsiderTrade.transaction_date))
            .limit(1)
        )
        
        result = await db.execute(query)
        last_trade_date = result.scalars().first()
        
        if not last_trade_date:
            return 365  # Default if no previous trade
            
        days_diff = (transaction_date - last_trade_date).days
        return min(days_diff, 365)  # Cap at 365 days
        
    async def _get_insider_trade_frequency(self, db: AsyncSession, insider_id: int) -> float:
        """
        Get the trading frequency of an insider (trades per year)
        
        Args:
            db: Database session
            insider_id: Insider ID
            
        Returns:
            Average number of trades per year
        """
        # Get all trades by this insider
        query = (
            select(InsiderTrade.transaction_date)
            .where(InsiderTrade.insider_id == insider_id)
            .order_by(InsiderTrade.transaction_date)
        )
        
        result = await db.execute(query)
        trade_dates = result.scalars().all()
        
        if not trade_dates or len(trade_dates) < 2:
            return 1.0  # Default if insufficient data
            
        # Calculate date range
        first_date = min(trade_dates)
        last_date = max(trade_dates)
        date_range_years = (last_date - first_date).days / 365.0
        
        if date_range_years < 0.1:  # Less than ~36 days
            return 12.0  # Cap at monthly frequency
            
        frequency = len(trade_dates) / date_range_years
        return min(frequency, 52.0)  # Cap at weekly frequency
        
    def _encode_company_size(self, market_cap: Optional[float]) -> int:
        """
        Encode company size based on market cap
        
        Args:
            market_cap: Market capitalization in USD
            
        Returns:
            Encoded size (0: small, 1: mid, 2: large)
        """
        if not market_cap:
            return 0
            
        market_cap_billions = float(market_cap) / 1_000_000_000
        
        if market_cap_billions < 2:
            return 0  # Small cap
        elif market_cap_billions < 10:
            return 1  # Mid cap
        else:
            return 2  # Large cap
            
    def _encode_sector(self, sector: Optional[str]) -> int:
        """
        Encode sector as an integer
        
        Args:
            sector: Company sector
            
        Returns:
            Encoded sector (0-11)
        """
        sectors = [
            "Technology", "Healthcare", "Financials", "Consumer Discretionary",
            "Industrials", "Communication Services", "Consumer Staples",
            "Energy", "Materials", "Utilities", "Real Estate"
        ]
        
        if not sector or sector not in sectors:
            return 0
            
        return sectors.index(sector)
        
    def _encode_insider_title(self, title: Optional[str]) -> int:
        """
        Encode insider title as an integer
        
        Args:
            title: Insider title
            
        Returns:
            Encoded title (0-5)
        """
        if not title:
            return 0
            
        title = title.lower()
        
        if "ceo" in title or "chief executive" in title:
            return 5
        elif "cfo" in title or "chief financial" in title:
            return 4
        elif "coo" in title or "chief operating" in title:
            return 3
        elif "director" in title:
            return 2
        elif "vp" in title or "vice president" in title:
            return 1
        else:
            return 0
            
    async def predict_price_movement(
        self, 
        db: AsyncSession, 
        trade_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        Predict price movement based on an insider trade
        
        Args:
            db: Database session
            trade_id: Insider trade ID
            
        Returns:
            Dictionary with prediction results
        """
        # Check if models are trained
        if not self.classification_model or not self.regression_model:
            logger.warning("Models not trained, cannot make predictions")
            return None
            
        # Check cache first
        cache_key = f"prediction:trade:{trade_id}"
        if self.cache_service:
            cached_result = await self.cache_service.get(cache_key)
            if cached_result:
                return cached_result
                
        # Get trade data
        query = (
            select(InsiderTrade)
            .options(
                joinedload(InsiderTrade.company),
                joinedload(InsiderTrade.insider)
            )
            .where(InsiderTrade.id == trade_id)
        )
        
        result = await db.execute(query)
        trade = result.scalars().first()
        
        if not trade or not trade.company:
            logger.warning(f"Trade {trade_id} not found or missing company data")
            return None
            
        # Prepare features
        days_since_last_trade = await self._get_days_since_last_trade(
            db, 
            trade.company_id, 
            trade.insider_id, 
            trade.transaction_date
        )
        
        insider_trade_frequency = await self._get_insider_trade_frequency(
            db, 
            trade.insider_id
        )
        
        features = {
            'total_value': float(trade.total_value),
            'shares_traded': trade.shares_traded,
            'price_per_share': float(trade.price_per_share) if trade.price_per_share else 0.0,
            'days_since_last_trade': days_since_last_trade,
            'insider_trade_frequency': insider_trade_frequency,
            'company_size': self._encode_company_size(trade.company.market_cap if hasattr(trade.company, 'market_cap') else None),
            'sector_encoded': self._encode_sector(trade.company.sector),
            'transaction_type_encoded': 1 if trade.transaction_type == 'P' else 0,
            'insider_title_encoded': self._encode_insider_title(trade.insider.title if hasattr(trade.insider, 'title') else None),
            'market_cap': float(trade.company.market_cap) if hasattr(trade.company, 'market_cap') else 0.0,
            'pe_ratio': float(trade.company.pe_ratio) if hasattr(trade.company, 'pe_ratio') else 0.0,
        }
        
        # Create feature vector
        feature_vector = np.array([[features[col] for col in self.feature_columns]])
        
        # Make predictions
        direction_prob = self.classification_model.predict_proba(feature_vector)[0]
        up_probability = direction_prob[1]
        down_probability = direction_prob[0]
        
        predicted_change = self.regression_model.predict(feature_vector)[0]
        
        # Create result
        result = {
            'trade_id': trade_id,
            'company_name': trade.company.name,
            'company_ticker': trade.company.ticker,
            'transaction_date': trade.transaction_date.isoformat(),
            'transaction_type': 'Purchase' if trade.transaction_type == 'P' else 'Sale',
            'total_value': float(trade.total_value),
            'prediction': {
                'direction': 'up' if up_probability > down_probability else 'down',
                'up_probability': float(up_probability),
                'down_probability': float(down_probability),
                'predicted_change_pct': float(predicted_change),
                'confidence': float(max(up_probability, down_probability)),
            },
            'prediction_date': datetime.utcnow().isoformat(),
        }
        
        # Cache result
        if self.cache_service:
            await self.cache_service.set(
                cache_key, 
                result, 
                expiry=60*60*24  # 24 hours
            )
            
        return result
        
    async def get_top_predicted_trades(
        self, 
        db: AsyncSession, 
        limit: int = 10, 
        min_confidence: float = 0.7,
        direction: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get top predicted trades based on confidence
        
        Args:
            db: Database session
            limit: Maximum number of trades to return
            min_confidence: Minimum confidence threshold
            direction: Optional filter for direction ('up' or 'down')
            
        Returns:
            List of trade predictions
        """
        # Get recent trades
        query = (
            select(InsiderTrade)
            .options(
                joinedload(InsiderTrade.company),
                joinedload(InsiderTrade.insider)
            )
            .order_by(desc(InsiderTrade.transaction_date))
            .limit(100)  # Get recent trades to analyze
        )
        
        result = await db.execute(query)
        trades = result.scalars().all()
        
        # Make predictions for each trade
        predictions = []
        for trade in trades:
            prediction = await self.predict_price_movement(db, trade.id)
            if prediction and prediction['prediction']['confidence'] >= min_confidence:
                if direction and prediction['prediction']['direction'] != direction:
                    continue
                predictions.append(prediction)
                
        # Sort by confidence
        predictions.sort(key=lambda x: x['prediction']['confidence'], reverse=True)
        
        # Return top N
        return predictions[:limit]
        
    async def get_sector_prediction_summary(
        self, 
        db: AsyncSession
    ) -> Dict[str, Dict[str, Any]]:
        """
        Get prediction summary by sector
        
        Args:
            db: Database session
            
        Returns:
            Dictionary with sector prediction summaries
        """
        # Get recent trades grouped by sector
        query = (
            select(InsiderTrade, Company)
            .join(Company, InsiderTrade.company_id == Company.id)
            .order_by(desc(InsiderTrade.transaction_date))
            .limit(500)  # Limit to recent trades
        )
        
        result = await db.execute(query)
        trades_with_companies = result.all()
        
        # Group by sector
        sectors = {}
        for trade, company in trades_with_companies:
            sector = company.sector or "Unknown"
            if sector not in sectors:
                sectors[sector] = []
            sectors[sector].append(trade)
            
        # Make predictions for each sector
        sector_predictions = {}
        for sector, trades in sectors.items():
            up_count = 0
            down_count = 0
            total_confidence = 0
            avg_change = 0
            valid_predictions = 0
            
            for trade in trades[:20]:  # Limit to 20 trades per sector
                prediction = await self.predict_price_movement(db, trade.id)
                if prediction:
                    if prediction['prediction']['direction'] == 'up':
                        up_count += 1
                    else:
                        down_count += 1
                        
                    total_confidence += prediction['prediction']['confidence']
                    avg_change += prediction['prediction']['predicted_change_pct']
                    valid_predictions += 1
                    
            if valid_predictions > 0:
                sector_predictions[sector] = {
                    'up_count': up_count,
                    'down_count': down_count,
                    'total_trades': valid_predictions,
                    'avg_confidence': total_confidence / valid_predictions,
                    'avg_predicted_change': avg_change / valid_predictions,
                    'sentiment': 'bullish' if up_count > down_count else 'bearish',
                    'strength': abs(up_count - down_count) / valid_predictions if valid_predictions > 0 else 0,
                }
                
        return sector_predictions


# Create a singleton instance
predictive_analytics_service = PredictiveAnalyticsService()
