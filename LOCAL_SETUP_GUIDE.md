# 🚀 Insider Trading Application - Local Setup Guide

This guide provides instructions for running the Insider Trading Detection Application **without Docker** for testing purposes.

## 📋 Prerequisites

- Python 3.9+ installed
- Windows PowerShell or Command Prompt
- No paid services or external dependencies required

## 🔧 Quick Setup (Automated)

1. **Run the setup script:**
   ```
   .\setup_local.bat
   ```
   This script will:
   - Create a Python virtual environment
   - Install all required dependencies
   - Configure the application for SQLite mode

2. **Start the application:**
   ```
   .\venv\Scripts\activate.bat
   python run_local.py
   ```

3. **Access the application:**
   - API Documentation: http://localhost:8000/api/v1/docs
   - Main API: http://localhost:8000/api/v1/

## 🛠️ Manual Setup (Alternative)

If you prefer to set up manually:

1. **Create a virtual environment:**
   ```
   python -m venv venv
   .\venv\Scripts\activate.bat
   ```

2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   pip install python-jose[cryptography] sqlalchemy[asyncio] aiosqlite uvicorn
   ```

3. **Set environment variables:**
   ```
   set DATABASE_URL=sqlite:///./insider_trading.db
   set USE_SQLITE=true
   set TESTING=true
   set DISABLE_REDIS=true
   set DISABLE_SCHEDULED_TASKS=true
   ```

4. **Run the application:**
   ```
   python run_local.py
   ```

## 📊 What's Working in SQLite Mode

The SQLite mode provides a lightweight version with:

- Core API functionality
- User authentication
- Insider trade data management
- Risk management features
- Predictive analytics (limited functionality)

## ⚠️ Limitations in SQLite Mode

Some features have limited functionality:

- No real-time notifications (Redis disabled)
- No scheduled tasks
- Limited performance for large datasets
- Some advanced analytics features may be unavailable

## 🔍 Testing the Risk Management Features

1. **Access the API documentation:**
   - Go to http://localhost:8000/api/v1/docs

2. **Authenticate:**
   - Use the `/api/v1/auth/login` endpoint
   - Default credentials: `admin@example.com` / `admin`

3. **Test risk management endpoints:**
   - `/api/v1/risk-management/position-size`
   - `/api/v1/risk-management/stop-loss`
   - `/api/v1/risk-management/take-profit`
   - `/api/v1/risk-management/trade-plan`

## 💻 Troubleshooting

- **Missing dependencies:** Run `pip install -r requirements.txt`
- **Database errors:** Delete `insider_trading.db` and restart
- **Port conflicts:** Edit `run_local.py` to change the port from 8000

## 🔄 Upgrading to Full Version

When ready for production:

1. Install Docker Desktop
2. Run `.\start.bat` for the full application with all features
