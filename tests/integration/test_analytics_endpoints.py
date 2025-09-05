import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import patch, MagicMock

from app.db.models import User, Company, Insider, Filing, InsiderTrade
from app.core.security import create_access_token


@pytest.fixture
async def superuser_token_headers():
    """Return a valid token for the superuser."""
    return {"Authorization": f"Bearer {create_access_token(subject='admin@example.com')}"}


@pytest.fixture
async def normal_user_token_headers():
    """Return a valid token for a normal user."""
    return {"Authorization": f"Bearer {create_access_token(subject='user@example.com')}"}


@pytest.fixture
async def setup_test_data(db_session: AsyncSession):
    """Create test data for analytics endpoints."""
    # Create test users
    admin = User(
        email="admin@example.com",
        hashed_password="$2b$12$tVN1BbSYxHLSYHYVtGDJ8OzGcwBWfVwXA3.HCnTu7rlCvhF5UP8vy",  # "password"
        full_name="Admin User",
        is_active=True,
        is_superuser=True
    )
    user = User(
        email="user@example.com",
        hashed_password="$2b$12$tVN1BbSYxHLSYHYVtGDJ8OzGcwBWfVwXA3.HCnTu7rlCvhF5UP8vy",  # "password"
        full_name="Normal User",
        is_active=True,
        is_superuser=False
    )
    db_session.add_all([admin, user])
    await db_session.flush()
    
    # Create test companies
    tech_company = Company(
        cik="0000123456",
        ticker="TECH",
        name="Tech Corporation",
        sector="Technology"
    )
    health_company = Company(
        cik="0000789012",
        ticker="HLTH",
        name="Health Systems Inc",
        sector="Healthcare"
    )
    db_session.add_all([tech_company, health_company])
    await db_session.flush()
    
    # Create test insiders
    insider1 = Insider(
        cik="0000111111",
        name="John Executive",
        company_id=tech_company.id,
        title="CEO"
    )
    insider2 = Insider(
        cik="0000222222",
        name="Jane Director",
        company_id=health_company.id,
        title="Director"
    )
    db_session.add_all([insider1, insider2])
    await db_session.flush()
    
    # Create test filings
    filing1 = Filing(
        accession_number="0001234567-23-000001",
        form_type="Form 4",
        filing_date="2023-01-15",
        company_id=tech_company.id,
        insider_id=insider1.id,
        url="https://www.sec.gov/Archives/edgar/data/123456/000123456723000001/xslF345X03/primary_doc.xml",
        content="<XML>Form 4 content</XML>"
    )
    filing2 = Filing(
        accession_number="0001234567-23-000002",
        form_type="Form 4",
        filing_date="2023-01-20",
        company_id=health_company.id,
        insider_id=insider2.id,
        url="https://www.sec.gov/Archives/edgar/data/789012/000789012723000002/xslF345X03/primary_doc.xml",
        content="<XML>Form 4 content</XML>"
    )
    db_session.add_all([filing1, filing2])
    await db_session.flush()
    
    # Create test trades
    trade1 = InsiderTrade(
        filing_id=filing1.id,
        insider_id=insider1.id,
        company_id=tech_company.id,
        transaction_date="2023-01-10",
        transaction_type="PURCHASE",
        shares=1000,
        price_per_share=150.0,
        total_value=150000.0,
        shares_owned_after=5000
    )
    trade2 = InsiderTrade(
        filing_id=filing2.id,
        insider_id=insider2.id,
        company_id=health_company.id,
        transaction_date="2023-01-18",
        transaction_type="SALE",
        shares=500,
        price_per_share=75.0,
        total_value=37500.0,
        shares_owned_after=1500
    )
    db_session.add_all([trade1, trade2])
    
    await db_session.commit()


@pytest.mark.asyncio
async def test_get_dashboard_analytics(client: AsyncClient, normal_user_token_headers, setup_test_data):
    """Test the dashboard analytics endpoint."""
    # Mock the analytics service
    with patch('app.api.endpoints.analytics.get_analytics_service') as mock_get_service:
        mock_service = MagicMock()
        mock_service.get_dashboard_analytics.return_value = {
            "total_companies": 2,
            "total_insiders": 2,
            "total_filings": 2,
            "total_trades": 2,
            "recent_trades": [
                {
                    "id": 1,
                    "date": "2023-01-10",
                    "type": "PURCHASE",
                    "shares": 1000,
                    "value": 150000.0,
                    "insider_name": "John Executive",
                    "company_name": "Tech Corporation",
                    "ticker": "TECH"
                }
            ],
            "top_sectors": [
                {"sector": "Technology", "trade_count": 1},
                {"sector": "Healthcare", "trade_count": 1}
            ]
        }
        mock_get_service.return_value = mock_service
        
        # Make the request
        response = await client.post(
            "/api/v1/analytics/dashboard",
            headers=normal_user_token_headers,
            json={"date_range": "30d"}
        )
        
        # Check the response
        assert response.status_code == 200
        data = response.json()
        assert data["total_companies"] == 2
        assert data["total_insiders"] == 2
        assert len(data["recent_trades"]) == 1
        assert len(data["top_sectors"]) == 2


@pytest.mark.asyncio
async def test_get_sector_analytics(client: AsyncClient, normal_user_token_headers, setup_test_data):
    """Test the sector analytics endpoint."""
    # Mock the analytics service
    with patch('app.api.endpoints.analytics.get_analytics_service') as mock_get_service:
        mock_service = MagicMock()
        mock_service.get_sector_analytics.return_value = {
            "sector_trade_counts": [
                {"sector": "Technology", "count": 1},
                {"sector": "Healthcare", "count": 1}
            ],
            "sector_trade_values": [
                {"sector": "Technology", "value": 150000.0},
                {"sector": "Healthcare", "value": 37500.0}
            ],
            "sector_purchase_sale_ratio": [
                {"sector": "Technology", "ratio": 1.0},
                {"sector": "Healthcare", "ratio": 0.0}
            ]
        }
        mock_get_service.return_value = mock_service
        
        # Make the request
        response = await client.get(
            "/api/v1/analytics/sectors",
            headers=normal_user_token_headers
        )
        
        # Check the response
        assert response.status_code == 200
        data = response.json()
        assert len(data["sector_trade_counts"]) == 2
        assert len(data["sector_trade_values"]) == 2
        assert len(data["sector_purchase_sale_ratio"]) == 2


@pytest.mark.asyncio
async def test_get_company_analytics(client: AsyncClient, normal_user_token_headers, setup_test_data):
    """Test the company analytics endpoint."""
    # Mock the analytics service
    with patch('app.api.endpoints.analytics.get_analytics_service') as mock_get_service:
        mock_service = MagicMock()
        mock_service.get_company_analytics.return_value = {
            "trade_history": [
                {"date": "2023-01-10", "count": 1, "value": 150000.0}
            ],
            "insider_activity": [
                {"insider_name": "John Executive", "trade_count": 1, "total_value": 150000.0}
            ],
            "transaction_types": [
                {"type": "PURCHASE", "count": 1}
            ]
        }
        mock_get_service.return_value = mock_service
        
        # Make the request
        response = await client.get(
            "/api/v1/analytics/companies?company_id=1",
            headers=normal_user_token_headers
        )
        
        # Check the response
        assert response.status_code == 200
        data = response.json()
        assert len(data["trade_history"]) == 1
        assert len(data["insider_activity"]) == 1
        assert len(data["transaction_types"]) == 1


@pytest.mark.asyncio
async def test_get_insider_analytics(client: AsyncClient, normal_user_token_headers, setup_test_data):
    """Test the insider analytics endpoint."""
    # Mock the analytics service
    with patch('app.api.endpoints.analytics.get_analytics_service') as mock_get_service:
        mock_service = MagicMock()
        mock_service.get_insider_analytics.return_value = {
            "trade_history": [
                {
                    "date": "2023-01-10",
                    "type": "PURCHASE",
                    "shares": 1000,
                    "price": 150.0,
                    "value": 150000.0
                }
            ],
            "holdings_history": [
                {"date": "2023-01-10", "shares": 5000}
            ]
        }
        mock_get_service.return_value = mock_service
        
        # Make the request
        response = await client.get(
            "/api/v1/analytics/insiders?insider_id=1",
            headers=normal_user_token_headers
        )
        
        # Check the response
        assert response.status_code == 200
        data = response.json()
        assert len(data["trade_history"]) == 1
        assert len(data["holdings_history"]) == 1
