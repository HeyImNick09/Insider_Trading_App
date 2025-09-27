#!/bin/bash

# Production monitoring and backup script for Alpaca Paper Trading Integration
# This script should be run as a cron job on the production server

set -e  # Exit on error

# Configuration
APP_DIR="/opt/alpaca-integration"
BACKUP_DIR="/opt/backups/alpaca-integration"
LOG_DIR="$APP_DIR/logs"
DB_BACKUP_DIR="$BACKUP_DIR/db"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
MAX_BACKUPS=7  # Keep backups for a week

# Create backup directories if they don't exist
mkdir -p $BACKUP_DIR
mkdir -p $DB_BACKUP_DIR

# Function to send alert
send_alert() {
    local subject="$1"
    local message="$2"
    local severity="$3"
    
    echo "[$(date)] [$severity] $subject: $message" >> "$LOG_DIR/alerts.log"
    
    # Add your preferred alerting mechanism here
    # Examples: email, Slack, SMS, etc.
    # For example, to send an email:
    # echo "$message" | mail -s "[$severity] $subject" admin@example.com
}

# Check if containers are running
echo "Checking container status..."
if ! docker-compose -f $APP_DIR/docker-compose.yml ps | grep -q "Up"; then
    send_alert "Container Down" "One or more containers are not running" "CRITICAL"
    
    # Attempt to restart containers
    echo "Attempting to restart containers..."
    cd $APP_DIR
    docker-compose up -d
fi

# Check disk space
echo "Checking disk space..."
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 85 ]; then
    send_alert "Disk Space" "Disk usage is at $DISK_USAGE%" "WARNING"
fi

# Check memory usage
echo "Checking memory usage..."
MEMORY_USAGE=$(free | grep Mem | awk '{print $3/$2 * 100.0}' | cut -d. -f1)
if [ "$MEMORY_USAGE" -gt 90 ]; then
    send_alert "Memory Usage" "Memory usage is at $MEMORY_USAGE%" "WARNING"
fi

# Check CPU load
echo "Checking CPU load..."
CPU_LOAD=$(uptime | awk -F'[a-z]:' '{ print $2}' | awk -F',' '{ print $1}' | tr -d ' ')
CPU_LOAD_INT=$(echo "$CPU_LOAD" | cut -d. -f1)
if [ "$CPU_LOAD_INT" -gt 4 ]; then
    send_alert "CPU Load" "CPU load is at $CPU_LOAD" "WARNING"
fi

# Check log files for errors
echo "Checking log files for errors..."
if grep -i "error\|exception\|fail\|critical" "$LOG_DIR/app.log" | grep -i "$(date +"%Y-%m-%d")"; then
    ERROR_COUNT=$(grep -i "error\|exception\|fail\|critical" "$LOG_DIR/app.log" | grep -i "$(date +"%Y-%m-%d")" | wc -l)
    send_alert "Log Errors" "Found $ERROR_COUNT errors in today's logs" "WARNING"
fi

# Backup database
echo "Backing up database..."
docker-compose -f $APP_DIR/docker-compose.yml exec -T db pg_dump -U alpaca_user alpaca_trading > "$DB_BACKUP_DIR/db_backup_$TIMESTAMP.sql"
gzip "$DB_BACKUP_DIR/db_backup_$TIMESTAMP.sql"
echo "Database backup created at $DB_BACKUP_DIR/db_backup_$TIMESTAMP.sql.gz"

# Rotate backups (keep only the last MAX_BACKUPS)
echo "Rotating backups..."
ls -t $DB_BACKUP_DIR/db_backup_*.sql.gz | tail -n +$((MAX_BACKUPS+1)) | xargs -r rm

# Check for application updates
echo "Checking for application updates..."
cd $APP_DIR
if docker-compose pull | grep -q "Image is up to date"; then
    echo "No updates available"
else
    send_alert "Updates Available" "New Docker images are available" "INFO"
fi

echo "Monitoring completed successfully at $(date)"
