# Insider Trading Application

A professional-grade application for monitoring, analyzing, and executing trades based on insider trading activities across Technology, Healthcare, and Real Estate sectors. The application integrates with multiple broker APIs to enable automated trading with advanced risk management features.

## Features

### Core Features
- Real-time monitoring of SEC Form 4 filings
- Detection of trades >$1M across key sectors
- Advanced analytics and sector rankings
- Real-time notifications for significant trades
- Interactive dashboard with financial visualizations
- Historical search and pattern analysis
- User management with role-based access control
- Customizable alert settings by sector and trade value
- Email notifications with professional HTML templates
- Secure authentication with password reset functionality
- Batch notification processing for reduced email volume

### Trading Features
- Integration with multiple broker APIs (Alpaca, Interactive Brokers, TD Ameritrade)
- YFinance API integration for market data
- Broker failover mechanism for high availability
- Position sizing based on account value and prediction confidence
- Dynamic stop-loss and take-profit calculations
- Circuit breaker functionality to halt trading during excessive losses
- Market condition adjustments (bullish/bearish/neutral)
- Sector exposure limits to prevent overconcentration
- Comprehensive trade plans with risk-reward analysis

## Technology Stack

- **Backend**: FastAPI, Python 3.11+, Async SQLAlchemy
- **Data Processing**: Polars, DuckDB, PyArrow
- **Database**: PostgreSQL 16, Redis 7
- **Security**: JWT authentication, bcrypt password hashing
- **Email**: FastAPI Mail with HTML templates
- **Frontend**: React, Material-UI, React Router
- **Deployment**: Docker, Docker Compose
- **Documentation**: OpenAPI/Swagger
- **Testing**: Pytest, Jest, React Testing Library
- **Trading**: Alpaca API, Interactive Brokers API, TD Ameritrade API, YFinance API
- **Risk Management**: Custom position sizing, stop-loss, and circuit breaker algorithms

## Getting Started

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- SEC API credentials (for production use)

### Development Setup

```bash
# 1. Clone the repository
git clone <repository>
cd insider-trading-app

# 2. Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Unix/MacOS:
# source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment variables
# Copy the .env.template file to .env
cp .env.template .env
# Edit .env with your broker API credentials and other settings

# 5. Start development environment with Docker
docker-compose up -d

# 6. Run database migrations
alembic upgrade head

# 7. Initialize the database with seed data
python -m app.db.init_db

# 8. Start the application using the provided scripts
# To start just the backend:
python run_backend.py

# To start both backend and frontend:
python start_app.py
```

### API Documentation

Once the application is running, you can access the API documentation at:

- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

### Database Administration

PgAdmin is included in the Docker Compose setup and can be accessed at:

- http://localhost:5050
- Login with credentials from .env file (default: admin@example.com / admin)

## Project Structure

```
insider-trading-app/
├── alembic/                # Database migrations
│   └── versions/           # Migration scripts
├── app/                    # Backend application
│   ├── api/                # API endpoints
│   │   ├── endpoints/      # API route handlers
│   │   └── deps.py         # Dependency injection
│   ├── core/               # Core functionality
│   │   ├── config.py       # Configuration settings
│   │   └── security.py     # Authentication and security
│   ├── db/                 # Database models and connections
│   │   ├── models.py       # SQLAlchemy ORM models
│   │   └── session.py      # Database session management
│   ├── schemas/            # Pydantic models
│   │   ├── analytics.py    # Analytics schemas
│   │   ├── auth.py         # Authentication schemas
│   │   ├── base.py         # Base schemas
│   │   ├── trading.py      # Trading data schemas
│   │   └── user.py         # User schemas
│   ├── services/           # Business logic
│   │   ├── analytics.py    # Analytics services
│   │   ├── filings.py      # SEC filings services
│   │   ├── notifications.py # Notification services
│   │   ├── trades.py       # Insider trades services
│   │   └── user.py         # User management services
│   └── main.py             # Application entry point
├── broker_integration/     # Broker API integrations
│   ├── alpaca_broker.py    # Alpaca broker integration
│   ├── interactive_brokers_broker.py # Interactive Brokers integration
│   ├── td_ameritrade_broker.py # TD Ameritrade integration
│   └── yfinance_api.py     # YFinance market data integration
├── broker_manager/         # Broker management
│   ├── broker_manager.py   # Base broker manager
│   └── enhanced_broker_manager.py # Enhanced broker manager with failover
├── risk_management/        # Risk management functionality
│   ├── position_sizing.py  # Position sizing algorithms
│   ├── stop_loss.py        # Stop-loss calculations
│   └── circuit_breaker.py  # Circuit breaker implementation
├── frontend/              # Frontend React application
├── tests/                  # Test suite
├── .env                    # Environment variables
├── .env.template           # Environment variables template
├── alembic.ini             # Alembic configuration
├── docker-compose.yml      # Docker Compose configuration
├── Dockerfile              # Docker build configuration
├── main.py                 # Main application entry point
├── broker_api_enhanced.py  # Enhanced broker API endpoints
├── broker_status_api.py    # Broker status API endpoints
├── run_backend.py          # Backend server runner script
├── start_app.py            # Combined startup script
└── requirements.txt        # Python dependencies
```

## Database Schema

### Core Tables

#### Users
- `id`: Primary key
- `email`: Unique email address
- `hashed_password`: Bcrypt hashed password
- `full_name`: User's full name
- `is_active`: Whether user account is active
- `is_superuser`: Whether user has admin privileges

#### Companies
- `id`: Primary key
- `cik`: SEC Central Index Key (unique)
- `ticker`: Stock ticker symbol (unique)
- `name`: Company name
- `sector`: Industry sector (enum)

#### Insiders
- `id`: Primary key
- `cik`: SEC Central Index Key (unique)
- `name`: Insider's name
- `company_id`: Foreign key to Companies
- `title`: Position/title at company

#### Filings
- `id`: Primary key
- `accession_number`: SEC filing accession number (unique)
- `form_type`: Filing form type (e.g., "Form 4")
- `filing_date`: Date of filing
- `company_id`: Foreign key to Companies
- `insider_id`: Foreign key to Insiders
- `url`: URL to SEC filing
- `content`: Raw filing content

#### Insider Trades
- `id`: Primary key
- `filing_id`: Foreign key to Filings
- `insider_id`: Foreign key to Insiders
- `company_id`: Foreign key to Companies
- `transaction_date`: Date of transaction
- `transaction_type`: Type of transaction (enum: PURCHASE, SALE, etc.)
- `shares`: Number of shares
- `price_per_share`: Price per share
- `total_value`: Total transaction value
- `shares_owned_after`: Shares owned after transaction

### Supporting Tables

#### Alert Settings
- `id`: Primary key
- `user_id`: Foreign key to Users
- `min_trade_value`: Minimum trade value for alerts
- `sectors`: Array of sectors to monitor
- `email_alerts`: Whether to send email alerts
- `browser_alerts`: Whether to send browser alerts

#### Notifications
- `id`: Primary key
- `user_id`: Foreign key to Users
- `trade_id`: Foreign key to Insider Trades
- `title`: Notification title
- `message`: Notification message
- `is_read`: Whether notification has been read

#### Analytics Cache
- `id`: Primary key
- `cache_key`: Unique cache key
- `data`: Cached JSON data
- `expires_at`: Cache expiration timestamp

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/token` - Get access token
- `POST /api/v1/auth/password-reset` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password with token

### Users
- `GET /api/v1/users/` - List users (admin only)
- `POST /api/v1/users/` - Create user (admin only)
- `GET /api/v1/users/{user_id}` - Get user details
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user (admin only)
- `GET /api/v1/users/me` - Get current user profile

### Filings
- `GET /api/v1/filings/` - List filings with filters
- `GET /api/v1/filings/{filing_id}` - Get filing details
- `POST /api/v1/filings/` - Create filing (admin only)
- `PUT /api/v1/filings/{filing_id}` - Update filing (admin only)
- `DELETE /api/v1/filings/{filing_id}` - Delete filing (admin only)
- `POST /api/v1/filings/fetch-latest` - Fetch latest filings from SEC

### Insider Trades
- `GET /api/v1/trades/` - List trades with filters
- `GET /api/v1/trades/{trade_id}` - Get trade details
- `POST /api/v1/trades/` - Create trade (admin only)
- `PUT /api/v1/trades/{trade_id}` - Update trade (admin only)
- `DELETE /api/v1/trades/{trade_id}` - Delete trade (admin only)
- `GET /api/v1/trades/sector-summary` - Get sector trade summary

### Analytics
- `POST /api/v1/analytics/dashboard` - Get analytics dashboard
- `GET /api/v1/analytics/sectors` - Get sector analytics
- `GET /api/v1/analytics/companies` - Get company analytics
- `GET /api/v1/analytics/insiders` - Get insider analytics

### Notifications
- `GET /api/v1/notifications/` - List user notifications
- `GET /api/v1/notifications/{notification_id}` - Get notification details
- `PUT /api/v1/notifications/{notification_id}/read` - Mark notification as read
- `DELETE /api/v1/notifications/{notification_id}` - Delete notification
- `GET /api/v1/notifications/settings` - Get alert settings
- `PUT /api/v1/notifications/settings` - Update alert settings
- `POST /api/v1/notifications/send-email` - Send individual email notification
- `POST /api/v1/notifications/send-batch-email` - Send batch email notifications

### Broker Integration
- `GET /api/v1/broker/status` - Get status of all connected brokers
- `GET /api/v1/broker/market-data` - Get market data for specified symbols
- `POST /api/v1/broker/order` - Place a new order with the best available broker
- `GET /api/v1/broker/orders` - Get all orders across all brokers
- `GET /api/v1/broker/positions` - Get all positions across all brokers
- `GET /api/v1/broker/account` - Get account information from the best available broker
- `POST /api/v1/broker/add` - Add a new broker connection
- `DELETE /api/v1/broker/{broker_id}` - Remove a broker connection

### Risk Management
- `POST /api/v1/risk/position-size` - Calculate optimal position size
- `POST /api/v1/risk/stop-loss` - Calculate stop-loss levels
- `GET /api/v1/risk/circuit-breaker-status` - Get circuit breaker status
- `POST /api/v1/risk/trade-plan` - Generate a comprehensive trade plan
- `GET /api/v1/risk/exposure` - Get current sector exposure levels

## License

[MIT](LICENSE)
