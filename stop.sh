#!/bin/bash
echo "Stopping Insider Trading Detection Application..."

echo "Step 1: Stopping and removing containers..."
docker-compose down

echo "Step 2: Application has been stopped."
echo
echo "To restart the application, run: ./start.sh"
echo
