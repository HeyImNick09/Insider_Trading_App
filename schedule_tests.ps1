# Insider Trading App - Automated Test Scheduler
# This script sets up scheduled tasks to run tests automatically

param(
    [switch]$Daily = $false,
    [switch]$Weekly = $false,
    [switch]$Hourly = $false,
    [string]$CustomTime = "",
    [switch]$Help = $false
)

# Display help information
function Show-Help {
    Write-Host "Insider Trading App - Automated Test Scheduler"
    Write-Host "================================================"
    Write-Host ""
    Write-Host "This script creates scheduled tasks to run tests automatically."
    Write-Host ""
    Write-Host "Usage:"
    Write-Host "  .\schedule_tests.ps1 [-Daily] [-Weekly] [-Hourly] [-CustomTime <time>] [-Help]"
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -Daily        Create a daily scheduled task (runs at 3:00 AM)"
    Write-Host "  -Weekly       Create a weekly scheduled task (runs on Sunday at 4:00 AM)"
    Write-Host "  -Hourly       Create an hourly scheduled task"
    Write-Host "  -CustomTime   Specify a custom time in 24-hour format (HH:MM)"
    Write-Host "  -Help         Display this help message"
    Write-Host ""
    Write-Host "Examples:"
    Write-Host "  .\schedule_tests.ps1 -Daily"
    Write-Host "  .\schedule_tests.ps1 -Weekly"
    Write-Host "  .\schedule_tests.ps1 -Hourly"
    Write-Host "  .\schedule_tests.ps1 -CustomTime 22:30"
    Write-Host ""
}

# Check if help is requested
if ($Help) {
    Show-Help
    exit 0
}

# Get the current directory
$currentDir = Get-Location

# Define the test script path
$testScriptPath = Join-Path -Path $currentDir -ChildPath "run_tests_with_coverage.bat"

# Check if the test script exists
if (-not (Test-Path $testScriptPath)) {
    Write-Host "Error: Test script not found at $testScriptPath" -ForegroundColor Red
    exit 1
}

# Function to create a scheduled task
function Create-ScheduledTask {
    param(
        [string]$TaskName,
        [string]$Description,
        [string]$Trigger
    )
    
    # Check if the task already exists
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    
    if ($existingTask) {
        Write-Host "Task '$TaskName' already exists. Removing it..." -ForegroundColor Yellow
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }
    
    # Create the action to run the test script
    $action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$testScriptPath`"" -WorkingDirectory $currentDir
    
    # Create the trigger based on the schedule type
    switch ($Trigger) {
        "Daily" {
            $taskTrigger = New-ScheduledTaskTrigger -Daily -At 3am
        }
        "Weekly" {
            $taskTrigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 4am
        }
        "Hourly" {
            $taskTrigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1) -RepetitionDuration ([TimeSpan]::MaxValue)
        }
        default {
            try {
                $customTime = [DateTime]::ParseExact($Trigger, "HH:mm", $null)
                $taskTrigger = New-ScheduledTaskTrigger -Daily -At $customTime
            }
            catch {
                Write-Host "Error: Invalid time format. Please use HH:MM format (24-hour)." -ForegroundColor Red
                exit 1
            }
        }
    }
    
    # Create the principal (run with highest privileges)
    $principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType S4U -RunLevel Highest
    
    # Create the settings
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -WakeToRun
    
    # Register the scheduled task
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $taskTrigger -Principal $principal -Settings $settings -Description $Description
    
    Write-Host "Scheduled task '$TaskName' created successfully!" -ForegroundColor Green
}

# Create scheduled tasks based on parameters
$tasksCreated = $false

if ($Daily) {
    Create-ScheduledTask -TaskName "InsiderTradingApp_DailyTests" -Description "Run Insider Trading App tests daily" -Trigger "Daily"
    $tasksCreated = $true
}

if ($Weekly) {
    Create-ScheduledTask -TaskName "InsiderTradingApp_WeeklyTests" -Description "Run Insider Trading App tests weekly" -Trigger "Weekly"
    $tasksCreated = $true
}

if ($Hourly) {
    Create-ScheduledTask -TaskName "InsiderTradingApp_HourlyTests" -Description "Run Insider Trading App tests hourly" -Trigger "Hourly"
    $tasksCreated = $true
}

if ($CustomTime -ne "") {
    Create-ScheduledTask -TaskName "InsiderTradingApp_CustomTests" -Description "Run Insider Trading App tests at custom time" -Trigger $CustomTime
    $tasksCreated = $true
}

# If no tasks were created, show help
if (-not $tasksCreated) {
    Write-Host "No scheduling options selected." -ForegroundColor Yellow
    Show-Help
}

# Create a batch file wrapper for easier execution
$batchFilePath = Join-Path -Path $currentDir -ChildPath "schedule_tests.bat"
$batchContent = @"
@echo off
echo Insider Trading App - Test Scheduler
echo ===================================
echo.
echo Available scheduling options:
echo   1. Daily tests (runs at 3:00 AM)
echo   2. Weekly tests (runs on Sunday at 4:00 AM)
echo   3. Hourly tests
echo   4. Custom time
echo   5. Help
echo.
set /p option="Select an option (1-5): "

if "%option%"=="1" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Daily
) else if "%option%"=="2" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Weekly
) else if "%option%"=="3" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Hourly
) else if "%option%"=="4" (
    set /p custom_time="Enter custom time (HH:MM, 24-hour format): "
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -CustomTime "%custom_time%"
) else if "%option%"=="5" (
    powershell -ExecutionPolicy Bypass -File "%~dp0schedule_tests.ps1" -Help
) else (
    echo Invalid option selected.
    exit /b 1
)

echo.
echo Press any key to exit...
pause > nul
"@

Set-Content -Path $batchFilePath -Value $batchContent

Write-Host "Created batch file wrapper: $batchFilePath" -ForegroundColor Green
Write-Host "You can run this batch file to easily schedule tests without PowerShell execution policy issues."
