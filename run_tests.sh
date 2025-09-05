#!/bin/bash
echo "Running Insider Trading Detection Application Tests..."

echo "Step 1: Setting up test environment..."
export PYTHONPATH=$PYTHONPATH:$(pwd)

echo "Step 2: Running unit tests..."
python -m pytest tests/unit -v

echo "Step 3: Running integration tests..."
python -m pytest tests/integration -v

echo "Step 4: Tests completed!"
echo
