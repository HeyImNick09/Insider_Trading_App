# Insider Trading App Testing Infrastructure

## Overview

This document provides a comprehensive guide to the testing infrastructure for the Insider Trading App. The testing setup is designed to be robust, isolated, and compatible with Python 3.13 on Windows systems.

## Testing Components

### 1. Test Runners

| Runner | Description | Usage |
|--------|-------------|-------|
| `simple_test_runner.py` | Standalone test runner with no external dependencies | `python simple_test_runner.py` |
| `run_standalone_tests.bat` | Windows batch file to run standalone tests | `.\run_standalone_tests.bat` |
| `auto_test_setup.bat` | Automated environment setup and test execution | `.\auto_test_setup.bat` |
| `run_tests_with_coverage.bat` | Test runner with coverage reporting | `.\run_tests_with_coverage.bat` |

### 2. Test Types

- **Standalone Tests**: Located in `tests/standalone/`, these tests use mocked dependencies and don't require external services
- **Unit Tests**: Located in `tests/unit/`, these test individual components in isolation
- **Integration Tests**: Located in `tests/integration/`, these test interactions between components
- **API Tests**: Located in `tests/api/`, these test API endpoints

### 3. Mock Components

Mock modules are provided in `tests/mocks/` to simulate:
- Database connections
- Redis client
- Configuration settings
- External API clients

## Automated Testing Tools

### Permission Management

- **Set Permissions Script**: `set_permissions_and_test.bat`
  - Sets executable permissions for all script files
  - Runs tests to verify functionality

- **Pre-commit Hook**: `.git/hooks/pre-commit`
  - Automatically sets executable permissions before commits
  - Ensures consistent permissions across platforms

### CI/CD Integration

- **GitHub Actions Workflow**: `.github/workflows/test_and_permissions.yml`
  - Runs on push to main branches and pull requests
  - Sets up Python 3.13 environment
  - Sets file permissions
  - Runs tests with coverage reporting
  - Uploads test results as artifacts

### Coverage Reporting

- **Coverage Tool**: `run_tests_with_coverage.bat`
  - Generates HTML, XML, and terminal coverage reports
  - Opens HTML report automatically
  - Integrates with Codecov in CI/CD pipeline

## Quick Start Guide

### Running Tests Locally

1. **Simple Test Run**:
   ```
   .\auto_test_setup.bat
   ```

2. **Tests with Coverage**:
   ```
   .\run_tests_with_coverage.bat
   ```

3. **Set Permissions and Test**:
   ```
   .\set_permissions_and_test.bat
   ```

### Adding New Tests

1. Create a new test file in the appropriate directory:
   - `tests/standalone/` for standalone tests
   - `tests/unit/` for unit tests
   - `tests/integration/` for integration tests
   - `tests/api/` for API tests

2. Follow the existing test patterns:
   ```python
   import unittest
   from unittest.mock import patch, MagicMock

   class TestYourFeature(unittest.TestCase):
       def test_your_function(self):
           # Test implementation
           self.assertEqual(expected, actual)
   ```

3. Run the tests to verify:
   ```
   .\auto_test_setup.bat
   ```

## Troubleshooting

### Common Issues

1. **"Permission denied" when running scripts**
   - Solution: Run `set_permissions_and_test.bat`

2. **Import errors**
   - Solution: Ensure `PYTHONPATH` is set correctly in the environment

3. **Missing dependencies**
   - Solution: Run `auto_test_setup.bat` to install all required packages

4. **Test failures**
   - Check the test results in `simple_test_results.json`
   - Review coverage report in `htmlcov/index.html`

## Best Practices

1. **Always run tests before committing**:
   ```
   .\auto_test_setup.bat
   ```

2. **Check test coverage regularly**:
   ```
   .\run_tests_with_coverage.bat
   ```

3. **Keep tests isolated** from external dependencies

4. **Use mocks** for external services and databases

5. **Maintain executable permissions** using Git's `--chmod=+x` flag

## Additional Resources

- [PERMISSIONS_MANAGEMENT.md](./PERMISSIONS_MANAGEMENT.md) - Detailed guide on file permission management
- [WINDOWS_TEST_ENVIRONMENT.md](./WINDOWS_TEST_ENVIRONMENT.md) - Guide to the Windows Python test environment
