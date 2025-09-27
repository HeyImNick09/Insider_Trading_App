"""
Unit tests for SignalEvaluator class.
"""
import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta

import pytest
import pandas as pd
import numpy as np

from ..utils.signal_evaluator import SignalEvaluator
from ..models.signal import TradingSignal


class TestSignalEvaluator(unittest.TestCase):
    """Test cases for SignalEvaluator class."""
    
    def setUp(self):
        """Set up test environment."""
        # Create SignalEvaluator instance with default settings
        self.evaluator = SignalEvaluator(
            min_confidence=0.7,
            min_signal_age_minutes=5,
            max_signal_age_hours=24,
            preferred_signal_types=['Insider Buy', 'Earnings Beat', 'Analyst Upgrade'],
            sector_exposure_limit=0.25,
            max_signals_per_sector=3
        )
        
        # Create sample signals
        self.sample_signals = self._create_sample_signals()
    
    def _create_sample_signals(self):
        """Create sample signals for testing."""
        now = datetime.now()
        
        return [
            # High confidence, fresh signal, preferred type
            {
                'id': '1',
                'symbol': 'AAPL',
                'company_name': 'Apple Inc.',
                'signal_type': 'Insider Buy',
                'direction': 'buy',
                'confidence': 0.9,
                'generated_at': (now - timedelta(hours=6)).isoformat(),
                'source': 'SEC Form 4',
                'description': 'CEO purchased 10,000 shares',
                'current_price': 150.0,
                'sector': 'Technology',
                'market_cap': 2500000000000  # $2.5T
            },
            # Medium confidence, fresh signal, preferred type
            {
                'id': '2',
                'symbol': 'MSFT',
                'company_name': 'Microsoft Corporation',
                'signal_type': 'Earnings Beat',
                'direction': 'buy',
                'confidence': 0.8,
                'generated_at': (now - timedelta(hours=12)).isoformat(),
                'source': 'Earnings Report',
                'description': 'Q2 earnings beat by 15%',
                'current_price': 300.0,
                'sector': 'Technology',
                'market_cap': 2000000000000  # $2T
            },
            # Low confidence, should be filtered out
            {
                'id': '3',
                'symbol': 'GOOGL',
                'company_name': 'Alphabet Inc.',
                'signal_type': 'Analyst Upgrade',
                'direction': 'buy',
                'confidence': 0.6,
                'generated_at': (now - timedelta(hours=8)).isoformat(),
                'source': 'Goldman Sachs',
                'description': 'Upgraded to Buy from Neutral',
                'current_price': 120.0,
                'sector': 'Technology',
                'market_cap': 1500000000000  # $1.5T
            },
            # Too old, should be filtered out
            {
                'id': '4',
                'symbol': 'AMZN',
                'company_name': 'Amazon.com Inc.',
                'signal_type': 'Insider Buy',
                'direction': 'buy',
                'confidence': 0.85,
                'generated_at': (now - timedelta(hours=36)).isoformat(),
                'source': 'SEC Form 4',
                'description': 'Director purchased 5,000 shares',
                'current_price': 100.0,
                'sector': 'Consumer Discretionary',
                'market_cap': 1000000000000  # $1T
            },
            # Too new, should be filtered out
            {
                'id': '5',
                'symbol': 'META',
                'company_name': 'Meta Platforms Inc.',
                'signal_type': 'Earnings Beat',
                'direction': 'buy',
                'confidence': 0.75,
                'generated_at': (now - timedelta(minutes=2)).isoformat(),
                'source': 'Earnings Report',
                'description': 'Q1 earnings beat by 10%',
                'current_price': 200.0,
                'sector': 'Communication Services',
                'market_cap': 500000000000  # $500B
            },
            # Valid signal, different sector
            {
                'id': '6',
                'symbol': 'JPM',
                'company_name': 'JPMorgan Chase & Co.',
                'signal_type': 'Analyst Upgrade',
                'direction': 'buy',
                'confidence': 0.8,
                'generated_at': (now - timedelta(hours=10)).isoformat(),
                'source': 'Morgan Stanley',
                'description': 'Upgraded to Overweight from Equal-weight',
                'current_price': 140.0,
                'sector': 'Financials',
                'market_cap': 400000000000  # $400B
            },
            # Valid signal, non-preferred type
            {
                'id': '7',
                'symbol': 'NFLX',
                'company_name': 'Netflix Inc.',
                'signal_type': 'Price Target Increase',
                'direction': 'buy',
                'confidence': 0.75,
                'generated_at': (now - timedelta(hours=15)).isoformat(),
                'source': 'Bank of America',
                'description': 'Price target increased to $450 from $400',
                'current_price': 400.0,
                'sector': 'Communication Services',
                'market_cap': 180000000000  # $180B
            }
        ]
    
    def test_initialization(self):
        """Test SignalEvaluator initialization."""
        # Test with default settings
        evaluator = SignalEvaluator()
        self.assertEqual(evaluator.min_confidence, 0.7)
        self.assertEqual(evaluator.min_signal_age_minutes, 5)
        self.assertEqual(evaluator.max_signal_age_hours, 24)
        self.assertEqual(evaluator.preferred_signal_types, ['Insider Buy', 'Earnings Beat', 'Analyst Upgrade'])
        self.assertEqual(evaluator.sector_exposure_limit, 0.25)
        self.assertEqual(evaluator.max_signals_per_sector, 3)
        
        # Test with custom settings
        evaluator = SignalEvaluator(
            min_confidence=0.8,
            min_signal_age_minutes=10,
            max_signal_age_hours=48,
            preferred_signal_types=['Insider Buy', 'Institutional Buying'],
            sector_exposure_limit=0.3,
            max_signals_per_sector=5
        )
        self.assertEqual(evaluator.min_confidence, 0.8)
        self.assertEqual(evaluator.min_signal_age_minutes, 10)
        self.assertEqual(evaluator.max_signal_age_hours, 48)
        self.assertEqual(evaluator.preferred_signal_types, ['Insider Buy', 'Institutional Buying'])
        self.assertEqual(evaluator.sector_exposure_limit, 0.3)
        self.assertEqual(evaluator.max_signals_per_sector, 5)
    
    def test_filter_signals(self):
        """Test filter_signals method."""
        # Filter signals
        filtered_signals = self.evaluator.filter_signals(self.sample_signals)
        
        # Verify filtered signals
        self.assertEqual(len(filtered_signals), 4)  # 3 signals should be filtered out
        
        # Check that the right signals were filtered
        signal_ids = [s['id'] for s in filtered_signals]
        self.assertIn('1', signal_ids)  # High confidence, fresh signal
        self.assertIn('2', signal_ids)  # Medium confidence, fresh signal
        self.assertIn('6', signal_ids)  # Valid signal, different sector
        self.assertIn('7', signal_ids)  # Valid signal, non-preferred type
        
        self.assertNotIn('3', signal_ids)  # Low confidence, filtered out
        self.assertNotIn('4', signal_ids)  # Too old, filtered out
        self.assertNotIn('5', signal_ids)  # Too new, filtered out
    
    def test_filter_signals_with_custom_settings(self):
        """Test filter_signals method with custom settings."""
        # Create evaluator with custom settings
        evaluator = SignalEvaluator(
            min_confidence=0.6,  # Lower confidence threshold
            min_signal_age_minutes=1,  # Shorter minimum age
            max_signal_age_hours=48  # Longer maximum age
        )
        
        # Filter signals
        filtered_signals = evaluator.filter_signals(self.sample_signals)
        
        # Verify filtered signals
        self.assertEqual(len(filtered_signals), 6)  # Only 1 signal should be filtered out
        
        # Check that the right signals were included
        signal_ids = [s['id'] for s in filtered_signals]
        self.assertIn('1', signal_ids)
        self.assertIn('2', signal_ids)
        self.assertIn('3', signal_ids)  # Now included with lower confidence threshold
        self.assertIn('5', signal_ids)  # Now included with shorter minimum age
        self.assertIn('6', signal_ids)
        self.assertIn('7', signal_ids)
        
        self.assertNotIn('4', signal_ids)  # Still too old
    
    def test_rank_signals(self):
        """Test rank_signals method."""
        # Filter and rank signals
        filtered_signals = self.evaluator.filter_signals(self.sample_signals)
        ranked_signals = self.evaluator.rank_signals(filtered_signals)
        
        # Verify ranked signals
        self.assertEqual(len(ranked_signals), 4)
        
        # Check ranking order
        # Signal 1 should be first (highest confidence + preferred type)
        self.assertEqual(ranked_signals[0]['id'], '1')
        
        # Signal 2 should be second (high confidence + preferred type)
        self.assertEqual(ranked_signals[1]['id'], '2')
        
        # Signal 6 should be third (high confidence + preferred type but different sector)
        self.assertEqual(ranked_signals[2]['id'], '6')
        
        # Signal 7 should be last (high confidence but non-preferred type)
        self.assertEqual(ranked_signals[3]['id'], '7')
    
    def test_get_best_signals(self):
        """Test get_best_signals method."""
        # Get best signals
        best_signals = self.evaluator.get_best_signals(self.sample_signals, limit=3)
        
        # Verify best signals
        self.assertEqual(len(best_signals), 3)
        
        # Check that the right signals were selected
        signal_ids = [s['id'] for s in best_signals]
        self.assertIn('1', signal_ids)
        self.assertIn('2', signal_ids)
        
        # Either 6 or 7 should be included as the third signal
        self.assertTrue('6' in signal_ids or '7' in signal_ids)
    
    def test_get_best_signals_with_current_positions(self):
        """Test get_best_signals method with current positions."""
        # Get best signals with current positions
        best_signals = self.evaluator.get_best_signals(
            self.sample_signals,
            limit=3,
            current_positions=['AAPL', 'MSFT']  # Already have positions in these
        )
        
        # Verify best signals
        self.assertEqual(len(best_signals), 2)  # Only 2 valid signals left
        
        # Check that the right signals were selected
        signal_ids = [s['id'] for s in best_signals]
        self.assertNotIn('1', signal_ids)  # AAPL filtered out
        self.assertNotIn('2', signal_ids)  # MSFT filtered out
        self.assertIn('6', signal_ids)  # JPM included
        self.assertIn('7', signal_ids)  # NFLX included
    
    def test_calculate_position_size(self):
        """Test calculate_position_size method."""
        # Sample signal with high confidence
        high_confidence_signal = {
            'id': '1',
            'symbol': 'AAPL',
            'confidence': 0.9,
            'sector': 'Technology'
        }
        
        # Sample signal with medium confidence
        medium_confidence_signal = {
            'id': '2',
            'symbol': 'MSFT',
            'confidence': 0.7,
            'sector': 'Technology'
        }
        
        # Calculate position size for high confidence signal
        portfolio_value = 100000.0
        position_size, metadata = self.evaluator.calculate_position_size(
            high_confidence_signal,
            portfolio_value
        )
        
        # Verify position size calculation
        # For confidence 0.9, confidence_factor = 0.5 + (0.9 * 0.5) = 0.95
        # Position size = 100000 * 0.1 * 0.95 * 1.0 = 9500
        self.assertAlmostEqual(position_size, 9500.0)
        self.assertAlmostEqual(metadata['confidence_factor'], 0.95)
        
        # Calculate position size for medium confidence signal
        position_size, metadata = self.evaluator.calculate_position_size(
            medium_confidence_signal,
            portfolio_value
        )
        
        # Verify position size calculation
        # For confidence 0.7, confidence_factor = 0.5 + (0.7 * 0.5) = 0.85
        # Position size = 100000 * 0.1 * 0.85 * 1.0 = 8500
        self.assertAlmostEqual(position_size, 8500.0)
        self.assertAlmostEqual(metadata['confidence_factor'], 0.85)
        
        # Test with volatility adjustment
        position_size, metadata = self.evaluator.calculate_position_size(
            high_confidence_signal,
            portfolio_value,
            volatility=0.4  # High volatility
        )
        
        # Verify position size calculation with volatility
        # For volatility 0.4, volatility_factor = 1.0 - min(0.4 * 0.5, 0.5) = 0.8
        # Position size = 100000 * 0.1 * 0.95 * 0.8 = 7600
        self.assertAlmostEqual(position_size, 7600.0)
        self.assertAlmostEqual(metadata['volatility_factor'], 0.8)
    
    def test_calculate_risk_parameters(self):
        """Test calculate_risk_parameters method."""
        # Sample signal with high confidence
        high_confidence_signal = {
            'id': '1',
            'symbol': 'AAPL',
            'confidence': 0.9,
            'direction': 'buy',
            'sector': 'Technology'
        }
        
        # Calculate risk parameters
        current_price = 150.0
        position_size = 10000.0
        risk_params = self.evaluator.calculate_risk_parameters(
            high_confidence_signal,
            current_price,
            position_size
        )
        
        # Verify risk parameters calculation
        # For confidence 0.9, adjusted_stop_loss = 0.05 * (1.5 - 0.9) = 0.03
        # For confidence 0.9, adjusted_take_profit = 0.15 * 0.9 = 0.135
        self.assertAlmostEqual(risk_params['stop_loss_pct'], 0.03)
        self.assertAlmostEqual(risk_params['take_profit_pct'], 0.135)
        
        # For buy order:
        # Stop price = 150 * (1 - 0.03) = 145.5
        # Target price = 150 * (1 + 0.135) = 170.25
        self.assertAlmostEqual(risk_params['stop_price'], 145.5)
        self.assertAlmostEqual(risk_params['target_price'], 170.25)
        
        # Risk amount = 10000 * 0.03 = 300
        # Reward amount = 10000 * 0.135 = 1350
        # Risk-reward ratio = 1350 / 300 = 4.5
        self.assertAlmostEqual(risk_params['risk_amount'], 300.0)
        self.assertAlmostEqual(risk_params['reward_amount'], 1350.0)
        self.assertAlmostEqual(risk_params['risk_reward_ratio'], 4.5)
        
        # Test with sell direction
        sell_signal = {
            'id': '2',
            'symbol': 'MSFT',
            'confidence': 0.8,
            'direction': 'sell',
            'sector': 'Technology'
        }
        
        risk_params = self.evaluator.calculate_risk_parameters(
            sell_signal,
            current_price,
            position_size
        )
        
        # For confidence 0.8, adjusted_stop_loss = 0.05 * (1.5 - 0.8) = 0.035
        # For confidence 0.8, adjusted_take_profit = 0.15 * 0.8 = 0.12
        
        # For sell order:
        # Stop price = 150 * (1 + 0.035) = 155.25
        # Target price = 150 * (1 - 0.12) = 132.0
        self.assertAlmostEqual(risk_params['stop_price'], 155.25)
        self.assertAlmostEqual(risk_params['target_price'], 132.0)
    
    def test_parse_time_ago(self):
        """Test _parse_time_ago method."""
        now = datetime.now()
        
        # Test hours ago
        time_ago = self.evaluator._parse_time_ago('2 hours ago')
        expected_time = now - timedelta(hours=2)
        self.assertAlmostEqual(time_ago.timestamp(), expected_time.timestamp(), delta=5)
        
        # Test minutes ago
        time_ago = self.evaluator._parse_time_ago('30 minutes ago')
        expected_time = now - timedelta(minutes=30)
        self.assertAlmostEqual(time_ago.timestamp(), expected_time.timestamp(), delta=5)
        
        # Test days ago
        time_ago = self.evaluator._parse_time_ago('3 days ago')
        expected_time = now - timedelta(days=3)
        self.assertAlmostEqual(time_ago.timestamp(), expected_time.timestamp(), delta=5)
        
        # Test invalid format
        time_ago = self.evaluator._parse_time_ago('invalid format')
        self.assertAlmostEqual(time_ago.timestamp(), now.timestamp(), delta=5)
    
    def test_parse_confidence(self):
        """Test _parse_confidence method."""
        # Test percentage string
        confidence = self.evaluator._parse_confidence('85%')
        self.assertAlmostEqual(confidence, 0.85)
        
        # Test decimal string
        confidence = self.evaluator._parse_confidence('0.75')
        self.assertAlmostEqual(confidence, 0.75)
        
        # Test integer
        confidence = self.evaluator._parse_confidence(90)
        self.assertAlmostEqual(confidence, 0.9)
        
        # Test float
        confidence = self.evaluator._parse_confidence(0.65)
        self.assertAlmostEqual(confidence, 0.65)
        
        # Test invalid format
        confidence = self.evaluator._parse_confidence('invalid')
        self.assertAlmostEqual(confidence, 0.0)
    
    def test_get_type_priority(self):
        """Test _get_type_priority method."""
        # Test preferred types
        priority = self.evaluator._get_type_priority('Insider Buy')
        self.assertAlmostEqual(priority, 1.0)  # First in list
        
        priority = self.evaluator._get_type_priority('Earnings Beat')
        self.assertAlmostEqual(priority, 0.6666666666, places=6)  # Second in list
        
        priority = self.evaluator._get_type_priority('Analyst Upgrade')
        self.assertAlmostEqual(priority, 0.3333333333, places=6)  # Third in list
        
        # Test non-preferred type
        priority = self.evaluator._get_type_priority('Price Target Increase')
        self.assertAlmostEqual(priority, 0.0)  # Not in list
    
    def test_get_market_cap_score(self):
        """Test _get_market_cap_score method."""
        # Test micro-cap
        score = self.evaluator._get_market_cap_score(0.2)  # $200M
        self.assertAlmostEqual(score, 0.3)
        
        # Test small-cap
        score = self.evaluator._get_market_cap_score(1.5)  # $1.5B
        self.assertAlmostEqual(score, 0.7)
        
        # Test mid-cap (preferred)
        score = self.evaluator._get_market_cap_score(5.0)  # $5B
        self.assertAlmostEqual(score, 1.0)
        
        # Test large-cap
        score = self.evaluator._get_market_cap_score(50.0)  # $50B
        self.assertAlmostEqual(score, 0.8)
        
        # Test mega-cap
        score = self.evaluator._get_market_cap_score(200.0)  # $200B
        self.assertAlmostEqual(score, 0.6)
        
        # Test with raw dollars
        score = self.evaluator._get_market_cap_score(5000000000.0)  # $5B
        self.assertAlmostEqual(score, 1.0)
        
        # Test None value
        score = self.evaluator._get_market_cap_score(None)
        self.assertAlmostEqual(score, 0.5)
        
        # Test NaN value
        score = self.evaluator._get_market_cap_score(float('nan'))
        self.assertAlmostEqual(score, 0.5)


if __name__ == '__main__':
    unittest.main()
