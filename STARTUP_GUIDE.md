# Insider Trading Application - Startup Guide

This guide provides step-by-step instructions to get the Insider Trading Application running on your local machine with all API endpoints properly integrated and functional.

## Prerequisites

- Python 3.8+ installed
- Internet connection for package installation
- Administrator privileges (for installing packages)

## Step 1: Install Required Dependencies

Open a command prompt or PowerShell window and run:

```bash
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] python-multipart requests
```

## Step 2: Start the Application

1. Navigate to the application directory:
   ```bash
   cd C:\Users\nickp\CascadeProjects\Project_8_MASTERWORLDPLAN!!!\New\insider-trading-app
   ```

2. Run the unified application using the start_app.py script:
   ```bash
   python start_app.py
   ```

3. You should see output similar to:
   ```
   ================================================================================
   Insider Trading Application
   ================================================================================
   Starting servers...
   
   Application started successfully!
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Frontend UI: http://localhost:8080
   
   API Endpoints:
   - Original API endpoints: /api/auth, /api/users, /api/filings, etc.
   - V1 API endpoints: /api/v1/brokers, /api/v1/accounts, /api/v1/signals, etc.
   
   All endpoints are properly integrated and visible in Swagger UI.
   
   Press Ctrl+C to stop the servers
   ```
   
   The script will automatically:
   - Start the backend API server on port 8000
   - Start the frontend server on port 8080
   - Open your default web browser to the frontend UI

## Step 3: Access the Application

### Option 1: Frontend Dashboard

1. The frontend dashboard should automatically open in your default browser at:
   ```
   http://localhost:8080
   ```
2. This dashboard provides a user-friendly interface to interact with the API endpoints
3. The dashboard includes sections for:
   - Account Summary
   - Open Positions
   - Trading Signals
   - Risk Management
   - Broker Connections

### Option 2: API Documentation (Swagger UI)

1. Access the complete API documentation at:
   ```
   http://localhost:8000/docs
   ```
2. This will open the Swagger UI documentation where you can explore and test all API endpoints
3. All endpoints are organized by tags and properly documented

## Step 4: API Endpoints Structure

The API is organized into two main sections:

### Original API Endpoints

These endpoints are available under the `/api` prefix:

1. **Authentication**: `/api/auth/*`
   - `/api/auth/token` - Get access token

2. **Users**: `/api/users/*`
   - `/api/users/` - Get all users
   - `/api/users/{user_id}` - Get user by ID

3. **Filings**: `/api/filings/*`
   - `/api/filings/` - Get all filings
   - `/api/filings/{filing_id}` - Get filing by ID

4. **Trades**: `/api/trades/*`
   - `/api/trades/` - Get all trades
   - `/api/trades/{trade_id}` - Get trade by ID

5. **Analytics**: `/api/analytics/*`
   - `/api/analytics/` - Get analytics overview
   - `/api/analytics/performance` - Get performance metrics

6. **Notifications**: `/api/notifications/*`
   - `/api/notifications/` - Get all notifications

7. **Predictions**: `/api/predictions/*`
   - `/api/predictions/` - Get all predictions

8. **Risk Management**: `/api/risk-management/*`
   - `/api/risk-management/` - Get risk management settings

9. **Machine Learning**: `/api/ml/*`
   - `/api/ml/` - Get all ML models

### V1 API Endpoints

These enhanced endpoints are available under the `/api/v1` prefix:

1. **Brokers**: `/api/v1/brokers/*`
   - `/api/v1/brokers/` - Get all brokers
   - `/api/v1/brokers/{broker_id}` - Get broker by ID

2. **Accounts**: `/api/v1/accounts/*`
   - `/api/v1/accounts/` - Get all accounts
   - `/api/v1/accounts/{account_id}` - Get account by ID

3. **Positions**: `/api/v1/positions/*`
   - `/api/v1/positions/` - Get all positions
   - `/api/v1/positions/{position_id}` - Get position by ID

4. **Orders**: `/api/v1/orders/*`
   - `/api/v1/orders/` - Get all orders
   - `/api/v1/orders/{order_id}` - Get order by ID

5. **Paper Trading**: `/api/v1/paper-trading/*`
   - `/api/v1/paper-trading/status` - Get connection status
   - `/api/v1/paper-trading/account` - Get account information
   - `/api/v1/paper-trading/positions` - Get open positions

6. **Trading Signals**: `/api/v1/signals/*`
   - `/api/v1/signals/` - Get trading signals
   - `/api/v1/signals/filter` - Filter trading signals
   - `/api/v1/signals/types` - Get signal types

7. **Risk Management**: `/api/v1/risk/*`
   - `/api/v1/risk/config` - Update risk management configuration
   - `/api/v1/risk/reset/daily` - Reset daily metrics

## Step 5: Authentication

To access protected endpoints, you need to authenticate:

1. In the Swagger UI (/docs), click on the "Authorize" button or the "POST /api/auth/token" endpoint
2. Use the following credentials:
   - Username: admin@example.com
   - Password: admin123
3. Click "Execute" to get an access token
4. The token will be automatically applied to subsequent API calls in the Swagger UI

## Troubleshooting

### Application Won't Start

1. Check if ports 8000 (backend) or 8080 (frontend) are already in use:
   ```bash
   netstat -ano | findstr :8000
   netstat -ano | findstr :8080
   ```
2. If either port is in use, you can either:
   - Close the application using that port
   - Change the ports in start_app.py by modifying the BACKEND_PORT and FRONTEND_PORT constants

3. Check for missing dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Check the log files for detailed error messages:
   - backend_server.log - Backend server logs
   - app_startup.log - Application startup logs

### API Endpoint Issues

1. If specific endpoints aren't working, check the router prefixes in the corresponding files:
   - Original endpoints should have prefixes like `/auth`, `/users`, etc.
   - V1 endpoints should have prefixes like `/broker`, `/risk`, etc.

2. Verify the API router integration in api_router.py:
   ```bash
   python -c "import api_router; print(api_router.api_router.routes)"
   ```

3. Check for any import errors in the console output

### Frontend Connection Issues

1. Ensure CORS is properly configured in the backend

2. Check browser console for any JavaScript errors

3. Verify the API_BASE_URL in app.js is set correctly to 'http://localhost:8000/api'

4. Try accessing the API directly from the browser to verify it's responding:
   ```
   http://localhost:8000/api/v1/health/
   ```

### Authentication Issues

1. Make sure you're using the correct credentials (admin@example.com / admin123)

2. Check if the token is being properly applied in the Authorization header

3. If using the Swagger UI, make sure to click the "Authorize" button after obtaining the token

4. For API requests outside Swagger UI, include the token in the Authorization header:
   ```
   Authorization: Bearer your_token_here
   ```

## Next Steps

After successfully running the application with all endpoints properly integrated, you can:

1. **Connect to Real Broker APIs**:
   - Set up API keys for Alpaca, Interactive Brokers, or TD Ameritrade
   - Configure the broker connections in the application
   - Test paper trading functionality

2. **Enhance Risk Management**:
   - Fine-tune position sizing based on account value and prediction confidence
   - Adjust stop-loss and take-profit calculations
   - Configure circuit breaker thresholds for different market conditions

3. **Develop Advanced Trading Strategies**:
   - Create custom signal filters
   - Implement sector-specific trading rules
   - Develop machine learning models for prediction enhancement

4. **Expand the Frontend Dashboard**:
   - Add real-time market data visualization
   - Implement advanced charting capabilities
   - Create a more comprehensive portfolio management interface

5. **Set Up Automated Testing**:
   - Run the included test scripts to verify all functionality
   - Add additional test cases for new features
   - Implement continuous integration for automated testing
