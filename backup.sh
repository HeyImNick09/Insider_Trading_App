#!/bin/bash
# Insider Trading Detection Application - Database Backup Script
# This script creates backups of PostgreSQL database and Redis data

# Configuration
BACKUP_DIR="/var/backups/insider-trading-app"
POSTGRES_CONTAINER="insider-trading-postgres"
REDIS_CONTAINER="insider-trading-redis"
RETENTION_DAYS=30
S3_BUCKET="your-backup-bucket"  # Optional: for S3 backups
USE_S3=false                    # Set to true to enable S3 backups

# Create timestamp for backup files
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_PATH="${BACKUP_DIR}/${TIMESTAMP}"

# Ensure backup directory exists
mkdir -p $BACKUP_PATH

# Log function
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" >> "${BACKUP_DIR}/backup.log"
}

log "Starting backup process..."

# Create backup directory if it doesn't exist
if [ ! -d "$BACKUP_DIR" ]; then
    mkdir -p "$BACKUP_DIR"
    log "Created backup directory: $BACKUP_DIR"
fi

# Backup PostgreSQL database
log "Backing up PostgreSQL database..."
if docker ps | grep -q $POSTGRES_CONTAINER; then
    docker exec $POSTGRES_CONTAINER pg_dump -U postgres insider_trading > "${BACKUP_PATH}/postgres_backup.sql"
    if [ $? -eq 0 ]; then
        log "PostgreSQL backup completed successfully"
    else
        log "ERROR: PostgreSQL backup failed"
    fi
else
    log "ERROR: PostgreSQL container not running"
fi

# Backup Redis data
log "Backing up Redis data..."
if docker ps | grep -q $REDIS_CONTAINER; then
    # Trigger Redis SAVE command
    docker exec $REDIS_CONTAINER redis-cli SAVE
    # Copy the dump.rdb file
    docker cp $REDIS_CONTAINER:/data/dump.rdb "${BACKUP_PATH}/redis_backup.rdb"
    if [ $? -eq 0 ]; then
        log "Redis backup completed successfully"
    else
        log "ERROR: Redis backup failed"
    fi
else
    log "ERROR: Redis container not running"
fi

# Compress backups
log "Compressing backups..."
tar -czf "${BACKUP_PATH}.tar.gz" -C $BACKUP_DIR $TIMESTAMP
if [ $? -eq 0 ]; then
    log "Backup compression completed successfully"
    # Remove uncompressed backup directory
    rm -rf $BACKUP_PATH
else
    log "ERROR: Backup compression failed"
fi

# Upload to S3 if enabled
if [ "$USE_S3" = true ]; then
    log "Uploading backup to S3..."
    aws s3 cp "${BACKUP_PATH}.tar.gz" "s3://${S3_BUCKET}/backups/"
    if [ $? -eq 0 ]; then
        log "S3 upload completed successfully"
    else
        log "ERROR: S3 upload failed"
    fi
fi

# Clean up old backups
log "Cleaning up old backups..."
find $BACKUP_DIR -name "*.tar.gz" -type f -mtime +$RETENTION_DAYS -delete
if [ $? -eq 0 ]; then
    log "Cleanup of old backups completed successfully"
else
    log "ERROR: Cleanup of old backups failed"
fi

log "Backup process completed"
echo "Backup saved to: ${BACKUP_PATH}.tar.gz"
