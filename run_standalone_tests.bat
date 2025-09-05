@echo off
echo ===================================================================
echo Running Standalone Tests for Insider Trading App (Windows Environment)
echo ===================================================================
echo.

REM Set environment variables
set PYTHONPATH=%~dp0
set TESTING=True
set LOG_LEVEL=DEBUG

echo [INFO] Setting up environment...
echo [INFO] PYTHONPATH: %PYTHONPATH%
echo [INFO] Python version:
python --version
echo [INFO] Pytest version:
python -m pytest --version
echo.

echo [INFO] Running simple standalone tests (no SQLAlchemy dependencies)...
python simple_test_runner.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Simple tests failed with exit code %ERRORLEVEL%
    exit /b %ERRORLEVEL%
)

echo.
echo [INFO] Test results saved to simple_test_results.json
echo.
echo [SUCCESS] All standalone tests completed successfully!
echo ===================================================================
