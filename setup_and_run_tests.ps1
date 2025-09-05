# Windows PowerShell script to set up and run tests for the Insider Trading App
# This script automates all the necessary steps to set up the environment and run tests

# Stop on first error
$ErrorActionPreference = "Stop"

Write-Host "=======================================================================" -ForegroundColor Green
Write-Host "Insider Trading App - Windows Test Environment Setup and Test Runner" -ForegroundColor Green
Write-Host "=======================================================================" -ForegroundColor Green
Write-Host ""

# Check Python version
Write-Host "[STEP 1] Checking Python version..." -ForegroundColor Cyan
python --version
Write-Host ""

# Create virtual environment if it doesn't exist
Write-Host "[STEP 2] Setting up virtual environment..." -ForegroundColor Cyan
if (-not (Test-Path ".\venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
    Write-Host "Virtual environment created successfully!" -ForegroundColor Green
} else {
    Write-Host "Virtual environment already exists." -ForegroundColor Yellow
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
.\venv\Scripts\Activate
Write-Host "Virtual environment activated!" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "[STEP 3] Installing required dependencies..." -ForegroundColor Cyan
pip install fastapi pytest httpx pydantic-settings prometheus-client starlette-prometheus starlette-exporter
Write-Host "Dependencies installed successfully!" -ForegroundColor Green
Write-Host ""

# Set environment variables
Write-Host "[STEP 4] Setting environment variables..." -ForegroundColor Cyan
$env:PYTHONPATH = (Get-Location).Path
$env:TESTING = "True"
$env:LOG_LEVEL = "DEBUG"
Write-Host "Environment variables set:" -ForegroundColor Green
Write-Host "  PYTHONPATH: $env:PYTHONPATH"
Write-Host "  TESTING: $env:TESTING"
Write-Host "  LOG_LEVEL: $env:LOG_LEVEL"
Write-Host ""

# Run simple tests
Write-Host "[STEP 5] Running simple standalone tests..." -ForegroundColor Cyan
python simple_test_runner.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Simple tests failed with exit code $LASTEXITCODE" -ForegroundColor Red
    exit $LASTEXITCODE
}
Write-Host "Simple tests completed successfully!" -ForegroundColor Green
Write-Host ""

# Display test results
Write-Host "[STEP 6] Test results summary..." -ForegroundColor Cyan
if (Test-Path "simple_test_results.json") {
    $results = Get-Content -Raw -Path "simple_test_results.json" | ConvertFrom-Json
    Write-Host "Test Results:" -ForegroundColor Green
    Write-Host "  Success: $($results.success)"
    Write-Host "  Total Tests: $($results.total_tests)"
    Write-Host "  Passed: $($results.total_passed)"
    Write-Host "  Failed: $($results.total_failed)"
    Write-Host "  Errors: $($results.total_errors)"
    Write-Host "  Skipped: $($results.total_skipped)"
    Write-Host "  Duration: $($results.duration)s"
} else {
    Write-Host "Test results file not found!" -ForegroundColor Yellow
}
Write-Host ""

Write-Host "=======================================================================" -ForegroundColor Green
Write-Host "Test environment setup and tests completed successfully!" -ForegroundColor Green
Write-Host "=======================================================================" -ForegroundColor Green

# Deactivate virtual environment
deactivate
