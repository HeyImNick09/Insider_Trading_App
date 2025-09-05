"""
Standalone test runner for insider trading app tests.
This script runs tests directly without relying on pytest's conftest.py
"""
import unittest
import sys
import os
import importlib.util
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath('.'))

def load_test_module(file_path):
    """Load a test module from file path"""
    module_name = file_path.stem
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def discover_and_run_tests():
    """Discover and run all test files"""
    test_results = {}
    test_dir = Path("tests")
    
    # Find all test files
    test_files = list(test_dir.glob("**/*test_*.py"))
    
    # Sort test files by category
    test_files.sort(key=lambda x: str(x))
    
    for test_file in test_files:
        relative_path = str(test_file)
        print(f"\n\n{'='*80}\nRunning tests from: {relative_path}\n{'='*80}")
        
        try:
            # Try to load the module
            module = load_test_module(test_file)
            
            # Find all test classes in the module
            test_classes = [
                obj for name, obj in vars(module).items()
                if isinstance(obj, type) and issubclass(obj, unittest.TestCase) and obj != unittest.TestCase
            ]
            
            if test_classes:
                # Create a test suite from the test classes
                suite = unittest.TestSuite()
                for test_class in test_classes:
                    suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(test_class))
                
                # Run the tests
                runner = unittest.TextTestRunner(verbosity=2)
                result = runner.run(suite)
                
                # Store the results
                test_results[str(relative_path)] = {
                    'run': result.testsRun,
                    'errors': len(result.errors),
                    'failures': len(result.failures),
                    'skipped': len(result.skipped)
                }
            else:
                print(f"No test classes found in {relative_path}")
                test_results[str(relative_path)] = {
                    'run': 0,
                    'errors': 0,
                    'failures': 0,
                    'skipped': 0,
                    'note': 'No test classes found'
                }
        except Exception as e:
            print(f"Error loading or running tests from {relative_path}: {e}")
            test_results[str(relative_path)] = {
                'run': 0,
                'errors': 1,
                'failures': 0,
                'skipped': 0,
                'exception': str(e)
            }
    
    return test_results

def print_summary(results):
    """Print a summary of all test results"""
    print("\n\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    total_run = 0
    total_errors = 0
    total_failures = 0
    total_skipped = 0
    
    for file_path, result in results.items():
        status = "✅ PASSED" if result['errors'] == 0 and result['failures'] == 0 else "❌ FAILED"
        if result['run'] == 0 and 'note' in result:
            status = "⚠️ SKIPPED"
        
        print(f"{status} - {file_path}: {result['run']} tests, {result['errors']} errors, {result['failures']} failures")
        
        total_run += result['run']
        total_errors += result['errors']
        total_failures += result['failures']
        total_skipped += result['skipped']
    
    print("\nTOTAL SUMMARY:")
    print(f"Tests run: {total_run}")
    print(f"Errors: {total_errors}")
    print(f"Failures: {total_failures}")
    print(f"Skipped: {total_skipped}")
    
    if total_errors == 0 and total_failures == 0:
        print("\n✅ ALL TESTS PASSED")
    else:
        print(f"\n❌ TESTS FAILED: {total_errors + total_failures} issues found")

if __name__ == "__main__":
    results = discover_and_run_tests()
    print_summary(results)
