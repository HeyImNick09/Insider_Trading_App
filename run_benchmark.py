#!/usr/bin/env python
"""
Run benchmark tests for Insider Trading Application

This script runs the benchmark tests and generates a comprehensive report
comparing our application with similar trading signal platforms.
"""
import os
import sys
import argparse
import subprocess
import webbrowser
from datetime import datetime

# Default output directory
DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'benchmark_results')

def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Run benchmark tests for Insider Trading Application')
    parser.add_argument('--output-dir', '-o', default=DEFAULT_OUTPUT_DIR,
                      help='Output directory for benchmark results')
    parser.add_argument('--open-report', '-r', action='store_true',
                      help='Open benchmark report in browser after generation')
    parser.add_argument('--skip-tests', '-s', action='store_true',
                      help='Skip running pytest and only generate report')
    parser.add_argument('--verbose', '-v', action='store_true',
                      help='Verbose output')
    
    return parser.parse_args()

def run_pytest(output_dir, verbose=False):
    """Run pytest benchmark tests"""
    print("Running benchmark tests...")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Set environment variables
    env = os.environ.copy()
    env['BENCHMARK_OUTPUT_DIR'] = output_dir
    
    # Build pytest command
    cmd = [
        'pytest',
        'tests/benchmark/test_benchmark.py',
        '-v' if verbose else '-q',
        '--no-header',
        f'--benchmark-dir={output_dir}'
    ]
    
    # Run pytest
    result = subprocess.run(cmd, env=env, capture_output=not verbose)
    
    if result.returncode != 0:
        print("Benchmark tests failed!")
        if not verbose:
            print(result.stderr.decode('utf-8'))
        return False
    
    print("Benchmark tests completed successfully!")
    return True

def generate_report(output_dir, verbose=False):
    """Generate benchmark report"""
    print("Generating benchmark report...")
    
    # Import report generator
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'tests')))
    from benchmark.report_generator import generate_benchmark_report
    from benchmark.conftest import historical_signals
    
    # Generate report
    signals = historical_signals()
    report_path = generate_benchmark_report(signals, output_dir)
    
    print(f"Benchmark report generated at: {report_path}")
    return report_path

def open_report(report_path):
    """Open benchmark report in browser"""
    print(f"Opening benchmark report in browser: {report_path}")
    webbrowser.open(f'file://{os.path.abspath(report_path)}')

def main():
    """Main function"""
    args = parse_args()
    
    # Print banner
    print("=" * 80)
    print("Insider Trading Application Benchmark")
    print("=" * 80)
    print(f"Output directory: {args.output_dir}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 80)
    
    # Run pytest if not skipped
    if not args.skip_tests:
        success = run_pytest(args.output_dir, args.verbose)
        if not success:
            sys.exit(1)
    
    # Generate report
    report_path = generate_report(args.output_dir, args.verbose)
    
    # Open report in browser if requested
    if args.open_report:
        open_report(report_path)
    
    print("-" * 80)
    print("Benchmark completed successfully!")
    print("=" * 80)

if __name__ == '__main__':
    main()
