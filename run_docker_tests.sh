#!/bin/bash
echo "Running Insider Trading Detection Application Tests in Docker..."

echo "Step 1: Building and starting test containers..."
docker-compose -f docker-compose.test.yml up --build -d

echo "Step 2: Running tests..."
docker-compose -f docker-compose.test.yml run test-app

echo "Step 3: Stopping test containers..."
docker-compose -f docker-compose.test.yml down

echo "Step 4: Tests completed!"
echo
