"""
Advanced Test Runner for Insider Trading App
Handles test discovery, execution, and reporting with proper environment setup
"""
import os
import sys
import subprocess
import time
import json
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Configure environment
def setup_environment() -> None:
    """Set up the testing environment"""
    # Add the current directory to PYTHONPATH
    project_root = os.path.abspath(os.path.dirname(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    
    # Set environment variables
    os.environ["PYTHONPATH"] = project_root
    os.environ["TESTING"] = "True"
    os.environ["LOG_LEVEL"] = "DEBUG"
    
    print(f"[SETUP] Environment Setup:")
    print(f"  - Project Root: {project_root}")
    print(f"  - Python Version: {sys.version}")
    print(f"  - PYTHONPATH: {os.environ.get('PYTHONPATH')}")

# Test categories and their paths
TEST_CATEGORIES = {
    "health": ["tests/api/v1/endpoints/test_health.py"],
    "metrics": ["tests/api/v1/endpoints/test_metrics.py"],
    "middleware": ["tests/middleware/test_metrics_standalone.py"],
    "services": ["tests/services"],
    "unit": ["tests/unit"],
    "integration": ["tests/integration"]
}

def run_test_category(category: str, test_paths: List[str]) -> Tuple[bool, Dict[str, Any]]:
    """Run tests for a specific category"""
    print(f"\n{'='*80}")
    print(f"[TEST] Running {category.upper()} tests...")
    print(f"{'='*80}")
    
    success = True
    results = {
        "category": category,
        "tests_run": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "duration": 0,
        "details": []
    }
    
    start_time = time.time()
    
    for test_path in test_paths:
        cmd = ["python", "-m", "pytest", test_path, "-v"]
        print(f"[EXEC] Executing: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False
            )
            
            output = result.stdout
            error_output = result.stderr
            exit_code = result.returncode
            
            # Parse test results
            tests_run = output.count("PASSED") + output.count("FAILED") + output.count("SKIPPED") + output.count("ERROR")
            passed = output.count("PASSED")
            failed = output.count("FAILED")
            errors = output.count("ERROR")
            skipped = output.count("SKIPPED")
            
            results["tests_run"] += tests_run
            results["passed"] += passed
            results["failed"] += failed
            results["errors"] += errors
            results["skipped"] += skipped
            
            test_detail = {
                "path": test_path,
                "exit_code": exit_code,
                "tests_run": tests_run,
                "passed": passed,
                "failed": failed,
                "errors": errors,
                "skipped": skipped
            }
            results["details"].append(test_detail)
            
            # Print test output
            print(f"\n{output}")
            if error_output:
                print(f"[FAIL] Errors:\n{error_output}")
            
            if exit_code != 0:
                success = False
                
        except Exception as e:
            print(f"[FAIL] Error running tests: {e}")
            success = False
            results["errors"] += 1
            results["details"].append({
                "path": test_path,
                "exception": str(e)
            })
    
    end_time = time.time()
    results["duration"] = round(end_time - start_time, 2)
    
    # Print category summary
    status = "[PASS] PASSED" if success else "[FAIL] FAILED"
    print(f"\n{status} - {category.upper()} Tests Summary:")
    print(f"  - Tests Run: {results['tests_run']}")
    print(f"  - Passed: {results['passed']}")
    print(f"  - Failed: {results['failed']}")
    print(f"  - Errors: {results['errors']}")
    print(f"  - Skipped: {results['skipped']}")
    print(f"  - Duration: {results['duration']}s")
    
    return success, results

def run_all_tests() -> Dict[str, Any]:
    """Run all test categories and collect results"""
    setup_environment()
    
    overall_results = {
        "success": True,
        "categories": {},
        "summary": {
            "tests_run": 0,
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "skipped": 0,
            "duration": 0
        }
    }
    
    start_time = time.time()
    
    for category, test_paths in TEST_CATEGORIES.items():
        success, results = run_test_category(category, test_paths)
        overall_results["categories"][category] = results
        
        # Update summary
        overall_results["summary"]["tests_run"] += results["tests_run"]
        overall_results["summary"]["passed"] += results["passed"]
        overall_results["summary"]["failed"] += results["failed"]
        overall_results["summary"]["errors"] += results["errors"]
        overall_results["summary"]["skipped"] += results["skipped"]
        
        if not success:
            overall_results["success"] = False
    
    end_time = time.time()
    overall_results["summary"]["duration"] = round(end_time - start_time, 2)
    
    return overall_results

def print_overall_summary(results: Dict[str, Any]) -> None:
    """Print overall test summary with emoji indicators"""
    print("\n" + "="*80)
    print("[SUMMARY] OVERALL TEST SUMMARY")
    print("="*80)
    
    summary = results["summary"]
    status = "[PASS] PASSED" if results["success"] else "[FAIL] FAILED"
    
    print(f"\n{status} - Overall Test Results:")
    print(f"  - Total Tests Run: {summary['tests_run']}")
    print(f"  - Total Passed: {summary['passed']} [PASS]")
    print(f"  - Total Failed: {summary['failed']} {'[FAIL]' if summary['failed'] > 0 else ''}")
    print(f"  - Total Errors: {summary['errors']} {'[FAIL]' if summary['errors'] > 0 else ''}")
    print(f"  - Total Skipped: {summary['skipped']} {'[WARN]' if summary['skipped'] > 0 else ''}")
    print(f"  - Total Duration: {summary['duration']}s")
    
    # Category breakdown
    print("\nCategory Breakdown:")
    for category, results in results["categories"].items():
        status_emoji = "[PASS]" if results["failed"] == 0 and results["errors"] == 0 else "[FAIL]"
        print(f"  - {status_emoji} {category.upper()}: {results['passed']}/{results['tests_run']} passed")
    
    # Final status
    if results["success"]:
        print("\n[PASS] ALL TESTS PASSED SUCCESSFULLY!")
    else:
        print("\n[FAIL] SOME TESTS FAILED - See above for details")

if __name__ == "__main__":
    print("[START] Starting Insider Trading App Test Runner")
    results = run_all_tests()
    print_overall_summary(results)
    
    # Save results to file
    with open("test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    # Exit with appropriate code
    sys.exit(0 if results["success"] else 1)
