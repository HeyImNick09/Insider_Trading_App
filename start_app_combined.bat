@echo off
echo ================================================================================
echo Insider Trading Application - Combined Startup
echo ================================================================================
echo.
echo Starting both backend and frontend servers...
echo.

python start_combined.py

echo.
echo If the application didn't start properly, you can manually start the servers:
echo - Backend: python test_api_server.py
echo - Frontend: cd frontend ^& python -m http.server 8080
echo.
