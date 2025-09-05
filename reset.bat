@echo off
echo WARNING: This will completely reset the application and delete all data!
echo.
set /p confirm="Are you sure you want to continue? (y/n): "

if /i "%confirm%" neq "y" (
    echo Reset cancelled.
    exit /b
)

echo Step 1: Stopping and removing containers...
docker-compose down

echo Step 2: Removing Docker volumes...
docker volume rm insider-trading-app_postgres-data
docker volume rm insider-trading-app_redis-data

echo Step 3: Application has been completely reset.
echo.
echo To restart the application with a fresh database, run: start.bat
echo.
