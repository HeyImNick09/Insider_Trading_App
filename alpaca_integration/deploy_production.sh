#!/bin/bash

# Production deployment script for Alpaca Paper Trading Integration
# This script should be run on the production server

set -e  # Exit on error

# Configuration
APP_DIR="/opt/alpaca-integration"
BACKUP_DIR="/opt/backups/alpaca-integration"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

echo "Starting deployment at $(date)"

# Create directories if they don't exist
mkdir -p $APP_DIR
mkdir -p $BACKUP_DIR
mkdir -p $APP_DIR/logs
mkdir -p $APP_DIR/nginx/ssl

# Backup current deployment
if [ -f "$APP_DIR/docker-compose.yml" ]; then
    echo "Backing up current deployment..."
    tar -czf "$BACKUP_DIR/backup_$TIMESTAMP.tar.gz" -C $APP_DIR .
    echo "Backup created at $BACKUP_DIR/backup_$TIMESTAMP.tar.gz"
fi

# Copy new files
echo "Copying new files..."
cp docker-compose.yml $APP_DIR/
cp Dockerfile $APP_DIR/
cp production.env $APP_DIR/.env
cp -r nginx/conf.d $APP_DIR/nginx/

# Generate SSL certificates if they don't exist
if [ ! -f "$APP_DIR/nginx/ssl/cert.pem" ]; then
    echo "Generating self-signed SSL certificates..."
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout $APP_DIR/nginx/ssl/key.pem \
        -out $APP_DIR/nginx/ssl/cert.pem \
        -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
    
    echo "SSL certificates generated"
fi

# Pull latest images
echo "Pulling latest Docker images..."
cd $APP_DIR
docker-compose pull

# Stop and remove existing containers
echo "Stopping existing containers..."
docker-compose down

# Start new containers
echo "Starting new containers..."
docker-compose up -d

# Prune unused Docker resources
echo "Cleaning up Docker resources..."
docker system prune -af

echo "Deployment completed successfully at $(date)"

# Check container status
echo "Container status:"
docker-compose ps

# Check logs
echo "Application logs (last 10 lines):"
docker-compose logs --tail=10 app
