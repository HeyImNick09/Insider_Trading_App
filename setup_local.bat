@echo off
echo ===================================================
echo Insider Trading Application - Local Setup
echo ===================================================
echo.

echo Step 1: Creating Python virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo Step 2: Installing required dependencies...
pip install -r requirements.txt
pip install python-jose[cryptography] sqlalchemy[asyncio] aiosqlite uvicorn

echo.
echo Step 3: Setting up SQLite database...
set DATABASE_URL=sqlite:///./insider_trading.db
set USE_SQLITE=true
set TESTING=true
set DISABLE_REDIS=true
set DISABLE_SCHEDULED_TASKS=true

echo.
echo Setup complete! To run the application:
echo 1. Activate the virtual environment: venv\Scripts\activate.bat
echo 2. Run the application: python run_local.py
echo.
echo The application will be available at: http://localhost:8000/api/v1/docs
echo.
pause
