"""
Test script for app/api endpoints.

This script tests all endpoints in the app/api directory to ensure they are properly functional.
"""
import sys
import os
import requests
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("api_test")

# Constants
API_BASE_URL = "http://localhost:8000"
API_PREFIX = "/api"
TEST_API_KEY = "test_api_key"
HEADERS = {
    "Content-Type": "application/json",
    "X-API-Key": TEST_API_KEY
}

# Test data
TEST_USER = {
    "email": "test@example.com",
    "password": "password123"
}

def print_header(text):
    """Print a formatted header."""
    print(f"\n{'=' * 80}")
    print(f"{text.center(80)}")
    print(f"{'=' * 80}\n")

def print_test(endpoint):
    """Print test information."""
    print(f"Testing {endpoint}")

def print_pass(endpoint):
    """Print pass information."""
    print(f"PASS: {endpoint}")

def print_fail(endpoint, error):
    """Print fail information."""
    print(f"FAIL: {endpoint}")
    print(f"  Error: {error}")

def test_endpoint(method, endpoint, expected_status=200, data=None):
    """Test an API endpoint."""
    url = f"{API_BASE_URL}{API_PREFIX}{endpoint}"
    print_test(f"{method} {endpoint}")
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=HEADERS, timeout=5)
        elif method.upper() == "POST":
            response = requests.post(url, headers=HEADERS, json=data, timeout=5)
        elif method.upper() == "PUT":
            response = requests.put(url, headers=HEADERS, json=data, timeout=5)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=HEADERS, timeout=5)
        else:
            print_fail(f"{method} {endpoint}", f"Unsupported method: {method}")
            return False
        
        if response.status_code == expected_status:
            print_pass(f"{method} {endpoint}")
            return True
        else:
            print_fail(f"{method} {endpoint}", f"Expected status {expected_status}, got {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print_fail(f"{method} {endpoint}", str(e))
        return False

def test_original_endpoints():
    """Test original API endpoints."""
    print_header("Testing Original API Endpoints")
    
    results = []
    
    # Auth endpoints
    results.append(test_endpoint("POST", "/auth/token", 401, TEST_USER))
    
    # Users endpoints
    results.append(test_endpoint("GET", "/users/", 401))
    
    # Filings endpoints
    results.append(test_endpoint("GET", "/filings/", 401))
    
    # Trades endpoints
    results.append(test_endpoint("GET", "/trades/", 401))
    
    # Analytics endpoints
    results.append(test_endpoint("GET", "/analytics/", 401))
    
    # Notifications endpoints
    results.append(test_endpoint("GET", "/notifications/", 401))
    
    # Predictions endpoints
    results.append(test_endpoint("GET", "/predictions/", 401))
    
    # Risk Management endpoints
    results.append(test_endpoint("GET", "/risk-management/", 401))
    
    return results

def test_v1_endpoints():
    """Test v1 API endpoints."""
    print_header("Testing V1 API Endpoints")
    
    results = []
    
    # Anomalies endpoints
    results.append(test_endpoint("GET", "/v1/anomalies/", 401))
    
    # Anomaly Notifications endpoints
    results.append(test_endpoint("GET", "/v1/anomaly-notifications/", 401))
    
    # Health endpoints
    results.append(test_endpoint("GET", "/v1/health/", 200))
    
    # Metrics endpoints
    results.append(test_endpoint("GET", "/v1/metrics/", 401))
    
    # ML endpoints
    results.append(test_endpoint("GET", "/v1/ml/", 401))
    
    # Data Retention endpoints
    results.append(test_endpoint("GET", "/v1/data-retention/", 401))
    
    # Backup endpoints
    results.append(test_endpoint("GET", "/v1/backup/", 401))
    
    # Audit endpoints
    results.append(test_endpoint("GET", "/v1/audit/", 401))
    
    # Monitoring endpoints
    results.append(test_endpoint("GET", "/v1/monitoring/", 401))
    
    # Errors endpoints
    results.append(test_endpoint("GET", "/v1/errors/", 401))
    
    # Feedback endpoints
    results.append(test_endpoint("GET", "/v1/feedback/", 401))
    
    # Experiments endpoints
    results.append(test_endpoint("GET", "/v1/experiments/", 401))
    
    # Brokers endpoints
    results.append(test_endpoint("GET", "/v1/brokers/", 401))
    
    # Accounts endpoints
    results.append(test_endpoint("GET", "/v1/accounts/", 401))
    
    # Positions endpoints
    results.append(test_endpoint("GET", "/v1/positions/", 401))
    
    # Orders endpoints
    results.append(test_endpoint("GET", "/v1/orders/", 401))
    
    return results

def test_additional_endpoints():
    """Test additional API endpoints."""
    print_header("Testing Additional API Endpoints")
    
    results = []
    
    # Paper Trading endpoints
    results.append(test_endpoint("GET", "/v1/paper-trading/status", 200))
    results.append(test_endpoint("GET", "/v1/paper-trading/account", 401))
    results.append(test_endpoint("GET", "/v1/paper-trading/positions", 401))
    results.append(test_endpoint("GET", "/v1/paper-trading/orders", 401))
    
    # Signal Filtering endpoints
    results.append(test_endpoint("GET", "/v1/signals/", 401))
    results.append(test_endpoint("POST", "/v1/signals/filter", 401))
    results.append(test_endpoint("GET", "/v1/signals/types", 401))
    
    # Risk Management endpoints
    results.append(test_endpoint("PUT", "/v1/risk/config", 401))
    
    return results

def main():
    """Main function."""
    print_header("API Endpoint Testing Script")
    print(f"Testing API endpoints at {API_BASE_URL}{API_PREFIX}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test original endpoints
    original_results = test_original_endpoints()
    
    # Test v1 endpoints
    v1_results = test_v1_endpoints()
    
    # Test additional endpoints
    additional_results = test_additional_endpoints()
    
    # Combine results
    all_results = original_results + v1_results + additional_results
    passed = sum(1 for result in all_results if result)
    failed = len(all_results) - passed
    
    # Print summary
    print_header("Test Summary")
    print(f"Total tests: {len(all_results)}")
    print(f"Passed tests: {passed}")
    print(f"Failed tests: {failed}")
    
    # Most endpoints will fail with 401 Unauthorized, which is expected
    # The important thing is that they respond, indicating they are functional
    print("\nNote: 401 Unauthorized responses are expected and indicate the endpoint is functional")
    print("but requires authentication. This is the correct behavior for protected endpoints.")
    
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
