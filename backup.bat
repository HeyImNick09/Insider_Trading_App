@echo off
REM Insider Trading Detection Application - Database Backup Script
REM This script creates backups of PostgreSQL database and Redis data

REM Configuration
set BACKUP_DIR=C:\backups\insider-trading-app
set POSTGRES_CONTAINER=insider-trading-postgres
set REDIS_CONTAINER=insider-trading-redis
set RETENTION_DAYS=30

REM Create timestamp for backup files
for /f "tokens=2 delims==" %%a in ('wmic OS Get localdatetime /value') do set "dt=%%a"
set "TIMESTAMP=%dt:~0,8%_%dt:~8,6%"
set "BACKUP_PATH=%BACKUP_DIR%\%TIMESTAMP%"

REM Ensure backup directory exists
if not exist "%BACKUP_PATH%" mkdir "%BACKUP_PATH%"

REM Log function
echo [%date% %time%] Starting backup process... >> "%BACKUP_DIR%\backup.log"

REM Create backup directory if it doesn't exist
if not exist "%BACKUP_DIR%" (
    mkdir "%BACKUP_DIR%"
    echo [%date% %time%] Created backup directory: %BACKUP_DIR% >> "%BACKUP_DIR%\backup.log"
)

REM Backup PostgreSQL database
echo [%date% %time%] Backing up PostgreSQL database... >> "%BACKUP_DIR%\backup.log"
docker ps | findstr /C:"%POSTGRES_CONTAINER%" > nul
if %errorlevel% equ 0 (
    docker exec %POSTGRES_CONTAINER% pg_dump -U postgres insider_trading > "%BACKUP_PATH%\postgres_backup.sql"
    if %errorlevel% equ 0 (
        echo [%date% %time%] PostgreSQL backup completed successfully >> "%BACKUP_DIR%\backup.log"
    ) else (
        echo [%date% %time%] ERROR: PostgreSQL backup failed >> "%BACKUP_DIR%\backup.log"
    )
) else (
    echo [%date% %time%] ERROR: PostgreSQL container not running >> "%BACKUP_DIR%\backup.log"
)

REM Backup Redis data
echo [%date% %time%] Backing up Redis data... >> "%BACKUP_DIR%\backup.log"
docker ps | findstr /C:"%REDIS_CONTAINER%" > nul
if %errorlevel% equ 0 (
    REM Trigger Redis SAVE command
    docker exec %REDIS_CONTAINER% redis-cli SAVE
    REM Copy the dump.rdb file
    docker cp %REDIS_CONTAINER%:/data/dump.rdb "%BACKUP_PATH%\redis_backup.rdb"
    if %errorlevel% equ 0 (
        echo [%date% %time%] Redis backup completed successfully >> "%BACKUP_DIR%\backup.log"
    ) else (
        echo [%date% %time%] ERROR: Redis backup failed >> "%BACKUP_DIR%\backup.log"
    )
) else (
    echo [%date% %time%] ERROR: Redis container not running >> "%BACKUP_DIR%\backup.log"
)

REM Compress backups
echo [%date% %time%] Compressing backups... >> "%BACKUP_DIR%\backup.log"
powershell -command "Compress-Archive -Path '%BACKUP_PATH%\*' -DestinationPath '%BACKUP_PATH%.zip'"
if %errorlevel% equ 0 (
    echo [%date% %time%] Backup compression completed successfully >> "%BACKUP_DIR%\backup.log"
    REM Remove uncompressed backup directory
    rmdir /S /Q "%BACKUP_PATH%"
) else (
    echo [%date% %time%] ERROR: Backup compression failed >> "%BACKUP_DIR%\backup.log"
)

REM Clean up old backups (requires forfiles command)
echo [%date% %time%] Cleaning up old backups... >> "%BACKUP_DIR%\backup.log"
forfiles /p "%BACKUP_DIR%" /s /m "*.zip" /d -%RETENTION_DAYS% /c "cmd /c del @path" 2>nul
if %errorlevel% equ 0 (
    echo [%date% %time%] Cleanup of old backups completed successfully >> "%BACKUP_DIR%\backup.log"
) else (
    echo [%date% %time%] No old backups to clean up or cleanup failed >> "%BACKUP_DIR%\backup.log"
)

echo [%date% %time%] Backup process completed >> "%BACKUP_DIR%\backup.log"
echo Backup saved to: %BACKUP_PATH%.zip
