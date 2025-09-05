"""
Standalone Test Runner for Isolated Tests
This script runs tests that don't depend on SQLAlchemy or other problematic dependencies
"""
import os
import sys
import unittest
import importlib.util
from pathlib import Path
import json
import time
import pytest

# Add the project root to the Python path
project_root = os.path.abspath(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Set environment variables
os.environ["PYTHONPATH"] = project_root
os.environ["TESTING"] = "True"
os.environ["LOG_LEVEL"] = "DEBUG"

# Standalone test files that don't depend on SQLAlchemy
STANDALONE_TESTS = [
    "tests/standalone/test_health_standalone.py"
]

class TestResult:
    """Simple test result class to track test outcomes"""
    def __init__(self):
        self.tests_run = 0
        self.passed = 0
        self.failed = 0
        self.errors = 0
        self.skipped = 0
        self.failures = []
        self.errors_list = []
        self.skipped_tests = []
        
    def add_success(self):
        self.tests_run += 1
        self.passed += 1
        
    def add_failure(self, test_name, message):
        self.tests_run += 1
        self.failed += 1
        self.failures.append((test_name, message))
        
    def add_error(self, test_name, error):
        self.tests_run += 1
        self.errors += 1
        self.errors_list.append((test_name, error))
        
    def add_skip(self, test_name, reason):
        self.tests_run += 1
        self.skipped += 1
        self.skipped_tests.append((test_name, reason))

class StandaloneTestRunner(unittest.TextTestRunner):
    """Custom test runner for standalone tests"""
    def __init__(self, stream=None, descriptions=True, verbosity=1):
        super().__init__(stream, descriptions, verbosity)
        self.result = TestResult()
        
    def run(self, test):
        """Run the test case"""
        result = super().run(test)
        
        # Transfer results to our custom result object
        self.result.tests_run = result.testsRun
        self.result.passed = result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped)
        self.result.failed = len(result.failures)
        self.result.errors = len(result.errors)
        self.result.skipped = len(result.skipped)
        self.result.failures = result.failures
        self.result.errors_list = result.errors
        self.result.skipped_tests = result.skipped
        
        return result

def load_test_module(file_path):
    """Load a test module from file path"""
    module_name = Path(file_path).stem
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None:
        print(f"[ERROR] Could not load module from {file_path}")
        return None
    
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
        return module
    except Exception as e:
        print(f"[ERROR] Failed to execute module {file_path}: {e}")
        return None

def run_standalone_test(test_file):
    """Run a standalone test file"""
    print(f"\n{'='*80}")
    print(f"[TEST] Running {test_file}...")
    print(f"{'='*80}")
    
    try:
        # Load the test module
        module = load_test_module(test_file)
        if module is None:
            return False, None
        
        # Find all test classes in the module
        test_classes = [
            obj for name, obj in vars(module).items()
            if isinstance(obj, type) and issubclass(obj, unittest.TestCase) and obj != unittest.TestCase
        ]
        
        if not test_classes:
            print(f"[WARN] No test classes found in {test_file}")
            return True, TestResult()
        
        # Create a test suite from the test classes
        suite = unittest.TestSuite()
        for test_class in test_classes:
            suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(test_class))
        
        # Run the tests
        runner = StandaloneTestRunner(verbosity=2)
        runner.run(suite)
        
        return True, runner.result
        
    except Exception as e:
        print(f"[ERROR] Failed to run test {test_file}: {e}")
        return False, None

def run_all_standalone_tests():
    """Run all standalone tests"""
    print("[INFO] Starting standalone test runner...")
    print(f"[INFO] Python version: {sys.version}")
    print(f"[INFO] PYTHONPATH: {os.environ.get('PYTHONPATH')}")
    
    results = {}
    overall_success = True
    total_tests = 0
    total_passed = 0
    total_failed = 0
    total_errors = 0
    total_skipped = 0
    
    start_time = time.time()
    
    for test_file in STANDALONE_TESTS:
        success, result = run_standalone_test(test_file)
        
        if not success:
            overall_success = False
            results[test_file] = {
                "success": False,
                "error": "Failed to run test"
            }
            continue
            
        if result is None:
            overall_success = False
            results[test_file] = {
                "success": False,
                "error": "No result returned"
            }
            continue
            
        # Update totals
        total_tests += result.tests_run
        total_passed += result.passed
        total_failed += result.failed
        total_errors += result.errors
        total_skipped += result.skipped
        
        # Store results
        results[test_file] = {
            "success": result.failed == 0 and result.errors == 0,
            "tests_run": result.tests_run,
            "passed": result.passed,
            "failed": result.failed,
            "errors": result.errors,
            "skipped": result.skipped,
            "failures": [(name, str(msg)) for name, msg in result.failures],
            "errors_list": [(name, str(error)) for name, error in result.errors_list],
            "skipped_tests": [(name, reason) for name, reason in result.skipped_tests]
        }
        
        # Print summary for this test file
        status = "[PASS]" if results[test_file]["success"] else "[FAIL]"
        print(f"\n{status} {test_file} Summary:")
        print(f"  - Tests Run: {result.tests_run}")
        print(f"  - Passed: {result.passed}")
        print(f"  - Failed: {result.failed}")
        print(f"  - Errors: {result.errors}")
        print(f"  - Skipped: {result.skipped}")
        
    end_time = time.time()
    duration = round(end_time - start_time, 2)
    
    # Print overall summary
    print("\n" + "="*80)
    print("[SUMMARY] STANDALONE TESTS SUMMARY")
    print("="*80)
    
    overall_status = "[PASS]" if overall_success else "[FAIL]"
    print(f"\n{overall_status} Overall Test Results:")
    print(f"  - Total Tests Run: {total_tests}")
    print(f"  - Total Passed: {total_passed}")
    print(f"  - Total Failed: {total_failed}")
    print(f"  - Total Errors: {total_errors}")
    print(f"  - Total Skipped: {total_skipped}")
    print(f"  - Total Duration: {duration}s")
    
    # Save results to file
    summary = {
        "success": overall_success,
        "total_tests": total_tests,
        "total_passed": total_passed,
        "total_failed": total_failed,
        "total_errors": total_errors,
        "total_skipped": total_skipped,
        "duration": duration,
        "test_results": results
    }
    
    with open("standalone_test_results.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    return overall_success, summary

if __name__ == "__main__":
    success, _ = run_all_standalone_tests()
    sys.exit(0 if success else 1)
