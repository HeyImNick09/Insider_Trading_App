@echo off
echo =======================================================================
echo Insider Trading App - Windows Test Environment Setup and Test Runner
echo =======================================================================
echo.

echo [STEP 1] Checking Python version...
python --version
echo.

echo [STEP 2] Setting up virtual environment...
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created successfully!
) else (
    echo Virtual environment already exists.
)

echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated!
echo.

echo [STEP 3] Installing required dependencies...
pip install fastapi pytest httpx pydantic-settings prometheus-client starlette-prometheus starlette-exporter requests
echo Dependencies installed successfully!
echo.

echo [STEP 4] Setting environment variables...
set PYTHONPATH=%CD%
set TESTING=True
set LOG_LEVEL=DEBUG
echo Environment variables set:
echo   PYTHONPATH: %PYTHONPATH%
echo   TESTING: %TESTING%
echo   LOG_LEVEL: %LOG_LEVEL%
echo.

echo [STEP 5] Running simple standalone tests...
python simple_test_runner.py
if %ERRORLEVEL% NEQ 0 (
    echo Simple tests failed with exit code %ERRORLEVEL%
    exit /b %ERRORLEVEL%
)
echo Simple tests completed successfully!
echo.

echo [STEP 6] Test results summary...
echo Test results saved to simple_test_results.json
echo.

echo =======================================================================
echo Test environment setup and tests completed successfully!
echo =======================================================================

echo Deactivating virtual environment...
call venv\Scripts\deactivate.bat
echo Virtual environment deactivated!
