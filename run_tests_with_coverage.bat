@echo off
echo =======================================================================
echo Insider Trading App - Test Runner with Coverage
echo =======================================================================
echo.

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH. Please install Python.
    exit /b 1
)

REM Check Python version
echo [STEP 1] Checking Python version...
python --version
echo.

REM Set up virtual environment
echo [STEP 2] Setting up virtual environment...
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists.
)

echo Activating virtual environment...
call venv\Scripts\activate
echo Virtual environment activated!
echo.

REM Install required dependencies
echo [STEP 3] Installing required dependencies...
pip install fastapi pytest httpx pydantic-settings prometheus-client starlette-prometheus starlette-exporter requests pytest-cov
echo Dependencies installed successfully!
echo.

REM Set environment variables
echo [STEP 4] Setting environment variables...
set PYTHONPATH=%CD%
set TESTING=True
set LOG_LEVEL=DEBUG
echo Environment variables set:
echo   PYTHONPATH: %PYTHONPATH%
echo   TESTING: %TESTING%
echo   LOG_LEVEL: %LOG_LEVEL%
echo.

REM Run tests with coverage
echo [STEP 5] Running tests with coverage...
python -m pytest tests/standalone --cov=app --cov-report=html --cov-report=xml --cov-report=term
echo.

REM Run simple test runner
echo [STEP 6] Running simple test runner...
python simple_test_runner.py --json-output simple_test_results.json
echo.

REM Display coverage report location
echo [STEP 7] Test coverage report...
echo Coverage report generated in:
echo   - HTML: %CD%\htmlcov\index.html
echo   - XML: %CD%\coverage.xml
echo.

REM Open HTML coverage report
echo [STEP 8] Opening HTML coverage report...
start "" "%CD%\htmlcov\index.html"
echo.

echo =======================================================================
echo Test coverage analysis completed!
echo =======================================================================
echo.

REM Deactivate virtual environment
echo Deactivating virtual environment...
call venv\Scripts\deactivate
echo Virtual environment deactivated!
