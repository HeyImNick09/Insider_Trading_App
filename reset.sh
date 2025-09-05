#!/bin/bash
echo "WARNING: This will completely reset the application and delete all data!"
echo

read -p "Are you sure you want to continue? (y/n): " confirm
if [[ $confirm != [yY] ]]; then
    echo "Reset cancelled."
    exit 1
fi

echo "Step 1: Stopping and removing containers..."
docker-compose down

echo "Step 2: Removing Docker volumes..."
docker volume rm insider-trading-app_postgres-data
docker volume rm insider-trading-app_redis-data

echo "Step 3: Application has been completely reset."
echo
echo "To restart the application with a fresh database, run: ./start.sh"
echo
