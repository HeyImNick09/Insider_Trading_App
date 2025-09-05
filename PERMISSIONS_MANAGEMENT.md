# File Permissions Management Guide

## Overview
This document explains how to manage file permissions for the Insider Trading App, ensuring that all script files have the proper executable permissions in both Windows and Unix-like environments.

## Why Permissions Matter
Proper file permissions are crucial for:
- Ensuring scripts can be executed directly
- Maintaining consistency across different operating systems
- Preventing "permission denied" errors when deploying
- Supporting cross-platform development

## Automated Permission Management

### Using the Permission Management Script
We've created an automated script that sets the correct permissions and runs tests to verify functionality:

```
.\set_permissions_and_test.bat
```

This script:
1. Sets executable permissions for Python files
2. Sets executable permissions for shell scripts
3. Sets executable permissions for batch files
4. Runs tests to verify functionality

### How It Works
The script uses Git's `--chmod=+x` flag to set the executable bit in the Git index:

```batch
git update-index --chmod=+x "filename"
git add --chmod=+x "filename"
```

This approach ensures that:
- Files are executable when checked out on Unix-like systems
- Permission changes are tracked in Git
- The executable bit is preserved across different platforms

## Manual Permission Management

### For Unix-like Systems (Linux/macOS)
To manually set executable permissions:

```bash
chmod +x filename
git add --chmod=+x filename
git commit -m "Set executable permission for filename"
```

### For Windows Systems
Windows doesn't use the executable bit, but you can still set it for Git:

```batch
git update-index --chmod=+x filename
git add --chmod=+x filename
git commit -m "Set executable permission for filename"
```

## Files That Should Be Executable

### Python Scripts
- `run_tests.py`
- `run_standalone_tests.py`
- `run_isolated_tests.py`
- `simple_test_runner.py`
- `test_runner.py`
- `isolated_test_metrics.py`
- `app/main.py`
- `app/services/*.py` (service modules)

### Shell Scripts (Unix)
- `run_tests.sh`
- `run_docker_tests.sh`
- `start.sh`
- `stop.sh`
- `reset.sh`
- `backup.sh`
- `deploy_prod.sh`

### Batch Files (Windows)
- `run_tests.bat`
- `run_standalone_tests.bat`
- `auto_test_setup.bat`
- `start.bat`
- `stop.bat`
- `reset.bat`
- `backup.bat`
- `deploy_prod.bat`

## Verifying Permissions
To verify that files have the correct permissions:

```bash
git ls-files --stage
```

Files with executable permissions will show mode `100755` instead of `100644`.

## Troubleshooting

### Common Issues
1. **"Permission denied" when running scripts**
   - Solution: Run the permission management script or manually set permissions

2. **Executable bit not preserved after checkout**
   - Solution: Ensure Git is configured to preserve file modes:
     ```
     git config core.fileMode true
     ```

3. **Different permissions on different systems**
   - Solution: Always use Git to manage permissions with `--chmod=+x`

### Getting Help
If you encounter permission issues, run the automated script first:
```
.\set_permissions_and_test.bat
```

If problems persist, check Git's configuration and ensure that file modes are being tracked correctly.
