@echo off
echo =======================================================================
echo Insider Trading App - Permission Management and Test Runner
echo =======================================================================
echo.

REM Check if Git is installed
where git >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Git is not installed or not in PATH. Please install Git.
    exit /b 1
)

echo [STEP 1] Setting executable permissions for script files...
echo.

REM List of files to make executable
set EXECUTABLE_FILES=^
run_tests.py^
 run_standalone_tests.py^
 run_isolated_tests.py^
 simple_test_runner.py^
 test_runner.py^
 isolated_test_metrics.py^
 app/main.py^
 app/services/trades.py^
 app/services/health.py^
 app/services/metrics.py

REM Set executable permissions using git
for %%f in (%EXECUTABLE_FILES%) do (
    if exist "%%f" (
        echo Setting executable permission for: %%f
        git update-index --chmod=+x "%%f"
        git add --chmod=+x "%%f"
    ) else (
        echo [WARNING] File not found: %%f
    )
)

echo.
echo [STEP 2] Setting executable permissions for shell scripts...
echo.

REM List of shell scripts to make executable
set SHELL_SCRIPTS=^
run_tests.sh^
 run_docker_tests.sh^
 start.sh^
 stop.sh^
 reset.sh^
 backup.sh^
 deploy_prod.sh

REM Set executable permissions for shell scripts
for %%f in (%SHELL_SCRIPTS%) do (
    if exist "%%f" (
        echo Setting executable permission for: %%f
        git update-index --chmod=+x "%%f"
        git add --chmod=+x "%%f"
    ) else (
        echo [WARNING] File not found: %%f
    )
)

echo.
echo [STEP 3] Setting executable permissions for batch files...
echo.

REM List of batch files to make executable
set BATCH_FILES=^
run_tests.bat^
 run_standalone_tests.bat^
 auto_test_setup.bat^
 start.bat^
 stop.bat^
 reset.bat^
 backup.bat^
 deploy_prod.bat

REM Set executable permissions for batch files
for %%f in (%BATCH_FILES%) do (
    if exist "%%f" (
        echo Setting executable permission for: %%f
        git update-index --chmod=+x "%%f"
        git add --chmod=+x "%%f"
    ) else (
        echo [WARNING] File not found: %%f
    )
)

echo.
echo [STEP 4] Running tests to verify functionality...
echo.

REM Run the simple test runner
echo Running simple standalone tests...
call .\auto_test_setup.bat

echo.
echo =======================================================================
echo Permission management and testing completed!
echo =======================================================================
echo.
echo To commit these permission changes, run:
echo git commit -m "Set executable permissions for script files"
echo.
