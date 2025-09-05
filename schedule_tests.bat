@echo off
echo Insider Trading App - Test Scheduler
echo ===================================
echo.
echo Available scheduling options:
echo   1. Daily tests (runs at 3:00 AM)
echo   2. Weekly tests (runs on Sunday at 4:00 AM)
echo   3. Hourly tests
echo   4. Custom time
echo   5. Help
echo.
set /p option="Select an option (1-5): "

if "%option%"=="1" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Daily
) else if "%option%"=="2" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Weekly
) else if "%option%"=="3" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Hourly
) else if "%option%"=="4" (
    set /p custom_time="Enter custom time (HH:MM, 24-hour format): "
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -CustomTime "%custom_time%"
) else if "%option%"=="5" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Help
) else (
    echo Invalid option selected.
    exit /b 1
)

echo.
echo Press any key to exit...
pause > nul
