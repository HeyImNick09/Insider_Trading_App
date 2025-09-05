# Insider Trading Detection Application Deployment Guide

This guide provides instructions for deploying the Insider Trading Detection Application to various environments.

## Table of Contents

- [Local Development Deployment](#local-development-deployment)
- [Production Deployment](#production-deployment)
  - [Server Requirements](#server-requirements)
  - [Manual Deployment](#manual-deployment)
  - [Automated Deployment with CI/CD](#automated-deployment-with-cicd)
- [Environment Variables](#environment-variables)
- [Database Migrations](#database-migrations)
- [Monitoring and Maintenance](#monitoring-and-maintenance)
- [Backup and Recovery](#backup-and-recovery)
- [Security Considerations](#security-considerations)

## Local Development Deployment

### Option 1: Docker-based Deployment

For local development with Docker, use the provided scripts:

1. Ensure Docker and Docker Compose are installed on your system
2. Copy `.env.example` to `.env` and update the values as needed
3. Run the application:
   ```bash
   # Windows
   start.bat
   
   # Linux/macOS
   chmod +x start.sh
   ./start.sh
   ```
4. Access the API documentation at http://localhost:8000/api/v1/docs
5. Access PgAdmin at http://localhost:5050 (login with credentials from .env file)
6. To stop the application:
   ```bash
   # Windows
   stop.bat
   
   # Linux/macOS
   chmod +x stop.sh
   ./stop.sh
   ```

### Option 2: Simplified SQLite Deployment (No Docker Required)

For a lightweight deployment without Docker, using SQLite as the database:

1. Ensure Python 3.8+ is installed on your system
2. Install the required dependencies:
   ```bash
   pip install -r requirements-sqlite.txt
   ```
3. Run the minimal application:
   ```bash
   python minimal_app.py
   ```
4. Access the API documentation at http://localhost:8000/docs
5. Default admin credentials:
   - Email: admin@example.com
   - Password: admin

This simplified deployment uses SQLite as the database and includes basic functionality for insider trading detection and risk management. It's ideal for testing and development on systems where Docker installation is not possible or desired.

## Production Deployment

### Server Requirements

- Linux server (Ubuntu 20.04 LTS or newer recommended)
- Docker and Docker Compose installed
- Minimum 4GB RAM, 2 CPU cores
- 20GB disk space (SSD recommended)
- Firewall configured to allow HTTP/HTTPS traffic
- Domain name with DNS configured (for HTTPS)

### Manual Deployment

1. Clone the repository on your production server:
   ```bash
   git clone https://github.com/yourusername/insider-trading-app.git
   cd insider-trading-app
   ```

2. Create and configure the `.env` file with production values:
   ```bash
   cp .env.example .env
   nano .env  # Edit with your production settings
   ```

3. Configure production settings:
   - Set strong passwords for database and Redis
   - Configure a proper SECRET_KEY
   - Set BACKEND_CORS_ORIGINS to your frontend domain
   - Configure email settings for notifications

4. Deploy with Docker Compose:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

5. Run database migrations:
   ```bash
   docker-compose -f docker-compose.prod.yml exec app alembic upgrade head
   ```

6. Initialize the database with seed data:
   ```bash
   docker-compose -f docker-compose.prod.yml exec app python -m app.db.init_db
   ```

7. Set up a reverse proxy (Nginx or Traefik) for HTTPS:

   Example Nginx configuration:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       return 301 https://$host$request_uri;
   }

   server {
       listen 443 ssl;
       server_name your-domain.com;

       ssl_certificate /path/to/fullchain.pem;
       ssl_certificate_key /path/to/privkey.pem;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

8. Obtain SSL certificates with Let's Encrypt:
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

### Automated Deployment with CI/CD

This project includes a GitHub Actions workflow for CI/CD. To use it:

1. Set up a production server with Docker and Docker Compose
2. Add the following secrets to your GitHub repository:
   - `DOCKERHUB_USERNAME`: Your Docker Hub username
   - `DOCKERHUB_TOKEN`: Your Docker Hub access token
   - `DEPLOY_HOST`: Your production server hostname/IP
   - `DEPLOY_USER`: SSH username for deployment
   - `DEPLOY_KEY`: SSH private key for deployment

3. Push to the main branch to trigger automatic deployment

4. The workflow will:
   - Run tests
   - Lint the code
   - Build and push Docker images
   - Deploy to your production server

## Environment Variables

Key environment variables for production:

| Variable | Description | Example |
|----------|-------------|---------|
| PROJECT_NAME | Application name | Insider Trading Detection |
| SECRET_KEY | Secret key for JWT | Use `openssl rand -hex 32` |
| BACKEND_CORS_ORIGINS | Allowed CORS origins | ["https://frontend.com"] |
| POSTGRES_SERVER | PostgreSQL server | postgres |
| POSTGRES_USER | PostgreSQL username | postgres |
| POSTGRES_PASSWORD | PostgreSQL password | StrongPassword123! |
| POSTGRES_DB | PostgreSQL database | insider_trading |
| REDIS_SERVER | Redis server | redis |
| SEC_API_USER_AGENT | SEC API user agent | Company Name admin@example.com |
| SMTP_* | Email server settings | See .env.example |

## Database Migrations

To create a new migration after model changes:

```bash
# Generate migration
docker-compose exec app alembic revision --autogenerate -m "description"

# Apply migration
docker-compose exec app alembic upgrade head

# Rollback migration
docker-compose exec app alembic downgrade -1
```

## Monitoring and Maintenance

1. Set up monitoring with Prometheus and Grafana:
   ```bash
   # Add to docker-compose.prod.yml
   prometheus:
     image: prom/prometheus
     volumes:
       - ./prometheus.yml:/etc/prometheus/prometheus.yml
     ports:
       - "9090:9090"
   
   grafana:
     image: grafana/grafana
     depends_on:
       - prometheus
     ports:
       - "3000:3000"
   ```

2. Configure log rotation:
   ```bash
   # Add to docker-compose.prod.yml
   logging:
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```

3. Regular maintenance tasks:
   - Monitor disk space usage
   - Check application logs for errors
   - Update dependencies regularly
   - Apply security patches promptly

## Backup and Recovery

1. Set up automated database backups:
   ```bash
   # Create backup script
   cat > backup.sh << 'EOF'
   #!/bin/bash
   TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
   BACKUP_DIR="/path/to/backups"
   
   # Backup PostgreSQL
   docker-compose exec -T postgres pg_dump -U postgres insider_trading > $BACKUP_DIR/db_$TIMESTAMP.sql
   
   # Compress backup
   gzip $BACKUP_DIR/db_$TIMESTAMP.sql
   
   # Remove backups older than 30 days
   find $BACKUP_DIR -name "db_*.sql.gz" -type f -mtime +30 -delete
   EOF
   
   chmod +x backup.sh
   ```

2. Schedule daily backups with cron:
   ```bash
   # Add to crontab
   0 2 * * * /path/to/backup.sh >> /path/to/backup.log 2>&1
   ```

3. Recovery procedure:
   ```bash
   # Restore from backup
   gunzip -c /path/to/backups/db_20250825_020000.sql.gz | docker-compose exec -T postgres psql -U postgres insider_trading
   ```

## Security Considerations

1. Secure your production environment:
   - Use strong, unique passwords
   - Keep all software updated
   - Enable firewall (ufw or firewalld)
   - Configure fail2ban to prevent brute force attacks
   - Use HTTPS only

2. API security:
   - Use rate limiting for API endpoints
   - Implement proper authentication and authorization
   - Validate all input data
   - Use secure headers (HSTS, CSP, etc.)

3. Database security:
   - Restrict database access to application only
   - Use least privilege principle for database users
   - Encrypt sensitive data
   - Regularly audit database access

4. Docker security:
   - Keep Docker and images updated
   - Use non-root users in containers
   - Scan images for vulnerabilities
   - Limit container resources

5. Regular security audits:
   - Conduct penetration testing
   - Review access logs
   - Check for unusual activity
   - Update security policies
