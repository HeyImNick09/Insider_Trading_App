"""
Direct API testing script for both Alpaca Paper Trading API and Signal Filtering API.
This script tests the API endpoints directly without relying on pytest framework.
"""
import os
import sys
import json
import time
import requests
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000"
# For testing the Swagger UI endpoints directly
SWAGGER_UI_URL = "http://localhost:8000/docs"
API_KEY = "test_api_key"  # Replace with your actual API key if needed

# Colors for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

# ASCII symbols for pass/fail
PASS_SYMBOL = "PASS:"
FAIL_SYMBOL = "FAIL:"

# Test results tracking
total_tests = 0
passed_tests = 0
failed_tests = []


def print_header(text):
    """Print a header with formatting."""
    print(f"\n{BLUE}{'=' * 80}{RESET}")
    print(f"{BLUE}{text.center(80)}{RESET}")
    print(f"{BLUE}{'=' * 80}{RESET}\n")


def print_test_result(test_name, passed, message=""):
    """Print test result with formatting."""
    global total_tests, passed_tests
    total_tests += 1
    
    if passed:
        passed_tests += 1
        print(f"{GREEN}{PASS_SYMBOL} {test_name}{RESET}")
    else:
        failed_tests.append(test_name)
        print(f"{RED}{FAIL_SYMBOL} {test_name}{RESET}")
        if message:
            print(f"  {RED}Error: {message}{RESET}")


def test_endpoint(method, endpoint, expected_status=200, headers=None, json_data=None, params=None):
    """Test an API endpoint and return the response."""
    url = f"{API_BASE_URL}{endpoint}"
    
    if headers is None:
        headers = {}
    
    if "X-API-Key" not in headers and endpoint != "/api/v1/paper-trading/status":
        headers["X-API-Key"] = API_KEY
    
    try:
        # Set a short timeout to avoid hanging
        if method.lower() == "get":
            response = requests.get(url, headers=headers, params=params, timeout=5)
        elif method.lower() == "post":
            response = requests.post(url, headers=headers, json=json_data, timeout=5)
        elif method.lower() == "delete":
            response = requests.delete(url, headers=headers, timeout=5)
        else:
            return None, f"Unsupported method: {method}"
        
        # Check status code
        if response.status_code != expected_status:
            return response, f"Expected status {expected_status}, got {response.status_code}"
        
        # Try to parse JSON response
        try:
            response_data = response.json()
        except json.JSONDecodeError:
            return response, "Invalid JSON response"
        
        return response, None
    except requests.exceptions.ConnectionError:
        return None, f"Connection error: Could not connect to {url}. Is the server running?"
    except requests.exceptions.Timeout:
        return None, f"Timeout error: The request to {url} timed out after 5 seconds"
    except requests.exceptions.RequestException as e:
        return None, f"Request error: {str(e)}"


def test_alpaca_paper_trading_api():
    """Test Alpaca Paper Trading API endpoints."""
    print_header("Testing Alpaca Paper Trading API")
    
    # Test GET /api/v1/paper-trading/status
    print(f"{YELLOW}Testing GET /api/v1/paper-trading/status{RESET}")
    response, error = test_endpoint("GET", "/api/v1/paper-trading/status")
    if error:
        print_test_result("GET /api/v1/paper-trading/status", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/paper-trading/status", "status" in data)
    
    # Test GET /api/v1/paper-trading/account
    print(f"{YELLOW}Testing GET /api/v1/paper-trading/account{RESET}")
    response, error = test_endpoint("GET", "/api/v1/paper-trading/account")
    if error:
        print_test_result("GET /api/v1/paper-trading/account", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/paper-trading/account", "id" in data and "cash" in data)
    
    # Test GET /api/v1/paper-trading/positions
    print(f"{YELLOW}Testing GET /api/v1/paper-trading/positions{RESET}")
    response, error = test_endpoint("GET", "/api/v1/paper-trading/positions")
    if error:
        print_test_result("GET /api/v1/paper-trading/positions", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/paper-trading/positions", isinstance(data, list))
    
    # Test GET /api/v1/paper-trading/orders
    print(f"{YELLOW}Testing GET /api/v1/paper-trading/orders{RESET}")
    response, error = test_endpoint("GET", "/api/v1/paper-trading/orders")
    if error:
        print_test_result("GET /api/v1/paper-trading/orders", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/paper-trading/orders", isinstance(data, list))
    
    # Test POST /api/v1/paper-trading/orders
    print(f"{YELLOW}Testing POST /api/v1/paper-trading/orders{RESET}")
    order_data = {
        "symbol": "AAPL",
        "qty": 1,
        "side": "buy",
        "order_type": "market",
        "time_in_force": "day"
    }
    response, error = test_endpoint("POST", "/api/v1/paper-trading/orders", json_data=order_data)
    if error:
        print_test_result("POST /api/v1/paper-trading/orders", False, error)
    else:
        data = response.json()
        print_test_result("POST /api/v1/paper-trading/orders", "id" in data and data["symbol"] == "AAPL")
    
    # Test GET /api/v1/paper-trading/performance
    print(f"{YELLOW}Testing GET /api/v1/paper-trading/performance{RESET}")
    response, error = test_endpoint("GET", "/api/v1/paper-trading/performance")
    if error:
        print_test_result("GET /api/v1/paper-trading/performance", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/paper-trading/performance", "total_return" in data)
    
    # Test GET /api/v1/paper-trading/auto-trading/status
    print(f"{YELLOW}Testing GET /api/v1/paper-trading/auto-trading/status{RESET}")
    response, error = test_endpoint("GET", "/api/v1/paper-trading/auto-trading/status")
    if error:
        print_test_result("GET /api/v1/paper-trading/auto-trading/status", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/paper-trading/auto-trading/status", "status" in data)


def test_signal_filtering_api():
    """Test Signal Filtering API endpoints."""
    print_header("Testing Signal Filtering API")
    
    # Test GET /api/v1/signals/
    print(f"{YELLOW}Testing GET /api/v1/signals/{RESET}")
    response, error = test_endpoint("GET", "/api/v1/signals/")
    if error:
        print_test_result("GET /api/v1/signals/", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/signals/", isinstance(data, list))
    
    # Test POST /api/v1/signals/filter
    print(f"{YELLOW}Testing POST /api/v1/signals/filter{RESET}")
    filter_data = {
        "min_confidence": 0.7,
        "profitable_only": True
    }
    response, error = test_endpoint("POST", "/api/v1/signals/filter", json_data=filter_data)
    if error:
        print_test_result("POST /api/v1/signals/filter", False, error)
    else:
        data = response.json()
        print_test_result("POST /api/v1/signals/filter", isinstance(data, list))
    
    # Test GET /api/v1/signals/types
    print(f"{YELLOW}Testing GET /api/v1/signals/types{RESET}")
    response, error = test_endpoint("GET", "/api/v1/signals/types")
    if error:
        print_test_result("GET /api/v1/signals/types", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/signals/types", isinstance(data, list))
    
    # Test GET /api/v1/signals/sectors
    print(f"{YELLOW}Testing GET /api/v1/signals/sectors{RESET}")
    response, error = test_endpoint("GET", "/api/v1/signals/sectors")
    if error:
        print_test_result("GET /api/v1/signals/sectors", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/signals/sectors", isinstance(data, list))
    
    # Test GET /api/v1/signals/symbols
    print(f"{YELLOW}Testing GET /api/v1/signals/symbols{RESET}")
    response, error = test_endpoint("GET", "/api/v1/signals/symbols")
    if error:
        print_test_result("GET /api/v1/signals/symbols", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/signals/symbols", isinstance(data, list))
    
    # Test GET /api/v1/signals/performance
    print(f"{YELLOW}Testing GET /api/v1/signals/performance{RESET}")
    response, error = test_endpoint("GET", "/api/v1/signals/performance")
    if error:
        print_test_result("GET /api/v1/signals/performance", False, error)
    else:
        data = response.json()
        print_test_result("GET /api/v1/signals/performance", "total_signals" in data)


def test_frontend_api_interaction():
    """Test frontend interaction with both APIs."""
    print_header("Testing Frontend API Interaction")
    
    # Test frontend API calls (simulating what the frontend would do)
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    # Test dashboard data loading
    print(f"{YELLOW}Testing dashboard data loading{RESET}")
    
    # Get account info
    response, error = test_endpoint("GET", "/api/v1/paper-trading/account", headers=headers)
    if error:
        print_test_result("Dashboard - Get account info", False, error)
    else:
        print_test_result("Dashboard - Get account info", True)
    
    # Get positions
    response, error = test_endpoint("GET", "/api/v1/paper-trading/positions", headers=headers)
    if error:
        print_test_result("Dashboard - Get positions", False, error)
    else:
        print_test_result("Dashboard - Get positions", True)
    
    # Get performance
    response, error = test_endpoint("GET", "/api/v1/paper-trading/performance", headers=headers)
    if error:
        print_test_result("Dashboard - Get performance", False, error)
    else:
        print_test_result("Dashboard - Get performance", True)
    
    # Test signal filtering
    print(f"{YELLOW}Testing signal filtering{RESET}")
    
    # Get signal types
    response, error = test_endpoint("GET", "/api/v1/signals/types", headers=headers)
    if error:
        print_test_result("Signal filtering - Get signal types", False, error)
    else:
        print_test_result("Signal filtering - Get signal types", True)
    
    # Filter signals
    filter_data = {
        "min_confidence": 0.7,
        "profitable_only": True
    }
    response, error = test_endpoint("POST", "/api/v1/signals/filter", headers=headers, json_data=filter_data)
    if error:
        print_test_result("Signal filtering - Filter signals", False, error)
    else:
        print_test_result("Signal filtering - Filter signals", True)


def print_summary():
    """Print test summary."""
    print_header("Test Summary")
    print(f"Total tests: {total_tests}")
    print(f"Passed tests: {GREEN}{passed_tests}{RESET}")
    print(f"Failed tests: {RED}{len(failed_tests)}{RESET}")
    
    if failed_tests:
        print(f"\n{RED}Failed tests:{RESET}")
        for test in failed_tests:
            print(f"{RED}- {test}{RESET}")


if __name__ == "__main__":
    print_header("API Testing Script")
    print(f"Testing API endpoints at {API_BASE_URL}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run tests
    test_alpaca_paper_trading_api()
    test_signal_filtering_api()
    test_frontend_api_interaction()
    
    # Print summary
    print_summary()
    
    # Exit with appropriate status code
    sys.exit(0 if len(failed_tests) == 0 else 1)
