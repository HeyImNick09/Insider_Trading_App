import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta

from app.services.analytics import AnalyticsService
from app.db.models import Company, Insider, InsiderTrade, Filing


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    session = AsyncMock()
    return session


@pytest.fixture
def analytics_service(mock_db_session):
    """Create an analytics service with a mock session."""
    return AnalyticsService(mock_db_session)


@pytest.mark.asyncio
async def test_get_dashboard_analytics(analytics_service, mock_db_session):
    """Test the get_dashboard_analytics method."""
    # Mock the cache check
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = None
    
    # Mock the query results
    mock_db_session.execute.return_value.all.side_effect = [
        [(10,)],  # total_companies
        [(5,)],   # total_insiders
        [(100,)], # total_filings
        [(50,)],  # total_trades
        [         # recent_trades
            (
                MagicMock(
                    id=1,
                    transaction_date=datetime.now() - timedelta(days=1),
                    transaction_type="PURCHASE",
                    shares=100,
                    price_per_share=10.0,
                    total_value=1000.0,
                    insider=MagicMock(name="John Doe"),
                    company=MagicMock(name="Tech Corp", ticker="TECH")
                ),
            )
        ],
        [         # top_sectors
            ("Technology", 30),
            ("Healthcare", 15),
            ("Real Estate", 5),
        ],
    ]
    
    # Call the method
    result = await analytics_service.get_dashboard_analytics()
    
    # Check the result
    assert result["total_companies"] == 10
    assert result["total_insiders"] == 5
    assert result["total_filings"] == 100
    assert result["total_trades"] == 50
    assert len(result["recent_trades"]) == 1
    assert len(result["top_sectors"]) == 3
    assert result["top_sectors"][0]["sector"] == "Technology"
    assert result["top_sectors"][0]["trade_count"] == 30


@pytest.mark.asyncio
async def test_get_sector_analytics(analytics_service, mock_db_session):
    """Test the get_sector_analytics method."""
    # Mock the cache check
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = None
    
    # Mock the query results
    mock_db_session.execute.return_value.all.side_effect = [
        [         # sector_trade_counts
            ("Technology", 30),
            ("Healthcare", 15),
            ("Real Estate", 5),
        ],
        [         # sector_trade_values
            ("Technology", 3000000.0),
            ("Healthcare", 1500000.0),
            ("Real Estate", 500000.0),
        ],
        [         # sector_purchase_sale_ratio
            ("Technology", 2.0),
            ("Healthcare", 1.5),
            ("Real Estate", 0.8),
        ],
    ]
    
    # Call the method
    result = await analytics_service.get_sector_analytics()
    
    # Check the result
    assert len(result["sector_trade_counts"]) == 3
    assert result["sector_trade_counts"][0]["sector"] == "Technology"
    assert result["sector_trade_counts"][0]["count"] == 30
    
    assert len(result["sector_trade_values"]) == 3
    assert result["sector_trade_values"][0]["sector"] == "Technology"
    assert result["sector_trade_values"][0]["value"] == 3000000.0
    
    assert len(result["sector_purchase_sale_ratio"]) == 3
    assert result["sector_purchase_sale_ratio"][0]["sector"] == "Technology"
    assert result["sector_purchase_sale_ratio"][0]["ratio"] == 2.0


@pytest.mark.asyncio
async def test_get_company_analytics(analytics_service, mock_db_session):
    """Test the get_company_analytics method."""
    # Mock the cache check
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = None
    
    # Mock the query results for company_id = 1
    mock_db_session.execute.return_value.all.side_effect = [
        [         # trade_history
            (datetime(2023, 1, 1), 10, 5),
            (datetime(2023, 2, 1), 15, 8),
            (datetime(2023, 3, 1), 20, 10),
        ],
        [         # insider_activity
            (MagicMock(name="John Doe"), 5, 1000000.0),
            (MagicMock(name="Jane Smith"), 3, 750000.0),
        ],
        [         # transaction_types
            ("PURCHASE", 8),
            ("SALE", 10),
        ],
    ]
    
    # Call the method
    result = await analytics_service.get_company_analytics(company_id=1)
    
    # Check the result
    assert len(result["trade_history"]) == 3
    assert result["trade_history"][0]["date"] == datetime(2023, 1, 1)
    assert result["trade_history"][0]["count"] == 10
    assert result["trade_history"][0]["value"] == 5
    
    assert len(result["insider_activity"]) == 2
    assert result["insider_activity"][0]["insider_name"] == "John Doe"
    assert result["insider_activity"][0]["trade_count"] == 5
    assert result["insider_activity"][0]["total_value"] == 1000000.0
    
    assert len(result["transaction_types"]) == 2
    assert result["transaction_types"][0]["type"] == "PURCHASE"
    assert result["transaction_types"][0]["count"] == 8


@pytest.mark.asyncio
async def test_get_insider_analytics(analytics_service, mock_db_session):
    """Test the get_insider_analytics method."""
    # Mock the cache check
    mock_db_session.execute.return_value.scalar_one_or_none.return_value = None
    
    # Mock the query results for insider_id = 1
    mock_db_session.execute.return_value.all.side_effect = [
        [         # trade_history
            (datetime(2023, 1, 1), "PURCHASE", 100, 10.0, 1000.0),
            (datetime(2023, 2, 1), "SALE", 50, 15.0, 750.0),
            (datetime(2023, 3, 1), "PURCHASE", 200, 12.0, 2400.0),
        ],
        [         # holdings_history
            (datetime(2023, 1, 1), 1000),
            (datetime(2023, 2, 1), 950),
            (datetime(2023, 3, 1), 1150),
        ],
    ]
    
    # Call the method
    result = await analytics_service.get_insider_analytics(insider_id=1)
    
    # Check the result
    assert len(result["trade_history"]) == 3
    assert result["trade_history"][0]["date"] == datetime(2023, 1, 1)
    assert result["trade_history"][0]["type"] == "PURCHASE"
    assert result["trade_history"][0]["shares"] == 100
    assert result["trade_history"][0]["price"] == 10.0
    assert result["trade_history"][0]["value"] == 1000.0
    
    assert len(result["holdings_history"]) == 3
    assert result["holdings_history"][0]["date"] == datetime(2023, 1, 1)
    assert result["holdings_history"][0]["shares"] == 1000
