"""
Production Deployment Script for Insider Trading Application

This script automates the deployment process for the Insider Trading Application
to production environments. It handles database backup, configuration, and service management.
"""
import os
import sys
import shutil
import logging
import argparse
import subprocess
import datetime
import sqlite3
import configparser
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("deployment.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("deployment")

# Default configuration
DEFAULT_CONFIG = {
    "app": {
        "name": "insider-trading-app",
        "version": "1.0.0",
        "port": "8000",
        "host": "0.0.0.0",
        "workers": "4",
        "log_level": "info"
    },
    "database": {
        "path": "./insider_trading.db",
        "backup_dir": "./backups"
    },
    "security": {
        "secret_key": "",  # Will be generated if empty
        "token_expire_minutes": "30"
    },
    "deployment": {
        "mode": "production",
        "static_dir": "./static",
        "ssl_cert": "",
        "ssl_key": ""
    }
}

def generate_secret_key():
    """Generate a secure random secret key"""
    import secrets
    return secrets.token_hex(32)

def load_config(config_file):
    """Load configuration from file or create default"""
    config = configparser.ConfigParser()
    
    if os.path.exists(config_file):
        logger.info(f"Loading configuration from {config_file}")
        config.read(config_file)
    else:
        logger.info(f"Creating default configuration at {config_file}")
        for section, options in DEFAULT_CONFIG.items():
            if not config.has_section(section):
                config.add_section(section)
            for key, value in options.items():
                if not config.has_option(section, key):
                    config.set(section, key, value)
        
        # Generate secret key if not present
        if not config.get("security", "secret_key"):
            config.set("security", "secret_key", generate_secret_key())
            
        # Save configuration
        with open(config_file, 'w') as f:
            config.write(f)
    
    return config

def backup_database(db_path, backup_dir):
    """Create a backup of the database"""
    if not os.path.exists(db_path):
        logger.error(f"Database file not found at {db_path}")
        return False
    
    # Create backup directory if it doesn't exist
    os.makedirs(backup_dir, exist_ok=True)
    
    # Create backup filename with timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(backup_dir, f"insider_trading_{timestamp}.db")
    
    try:
        # Copy database file
        shutil.copy2(db_path, backup_file)
        logger.info(f"Database backup created at {backup_file}")
        
        # Verify backup integrity
        conn = sqlite3.connect(backup_file)
        cursor = conn.cursor()
        cursor.execute("PRAGMA integrity_check")
        result = cursor.fetchone()[0]
        conn.close()
        
        if result == "ok":
            logger.info("Database backup integrity verified")
            return True
        else:
            logger.error(f"Database backup integrity check failed: {result}")
            return False
    except Exception as e:
        logger.error(f"Failed to backup database: {e}")
        return False

def check_dependencies():
    """Check if all required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import jose
        import passlib
        logger.info("All required dependencies are installed")
        return True
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        return False

def create_systemd_service(config, output_file):
    """Create a systemd service file for the application"""
    app_name = config.get("app", "name")
    port = config.get("app", "port")
    workers = config.get("app", "workers")
    
    service_content = f"""[Unit]
Description=Insider Trading Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory={os.getcwd()}
ExecStart={sys.executable} -m uvicorn minimal_app:app --host 0.0.0.0 --port {port} --workers {workers}
Restart=on-failure
Environment="SQLITE_DB_PATH={config.get("database", "path")}"
Environment="SECRET_KEY={config.get("security", "secret_key")}"
Environment="PORT={port}"

[Install]
WantedBy=multi-user.target
"""
    
    try:
        with open(output_file, 'w') as f:
            f.write(service_content)
        logger.info(f"Systemd service file created at {output_file}")
        return True
    except Exception as e:
        logger.error(f"Failed to create systemd service file: {e}")
        return False

def create_nginx_config(config, output_file):
    """Create an Nginx configuration file for the application"""
    app_name = config.get("app", "name")
    port = config.get("app", "port")
    ssl_cert = config.get("deployment", "ssl_cert")
    ssl_key = config.get("deployment", "ssl_key")
    
    # Determine if SSL is configured
    use_ssl = ssl_cert and ssl_key and os.path.exists(ssl_cert) and os.path.exists(ssl_key)
    
    nginx_content = f"""server {{
    listen 80;
    server_name _;
"""

    if use_ssl:
        nginx_content += f"""
    # Redirect HTTP to HTTPS
    return 301 https://$host$request_uri;
}}

server {{
    listen 443 ssl;
    server_name _;
    
    ssl_certificate {ssl_cert};
    ssl_certificate_key {ssl_key};
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
"""

    nginx_content += f"""
    location / {{
        proxy_pass http://127.0.0.1:{port};
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
    
    location /static/ {{
        alias {config.get("deployment", "static_dir")}/;
        expires 30d;
    }}
}}
"""
    
    try:
        with open(output_file, 'w') as f:
            f.write(nginx_content)
        logger.info(f"Nginx configuration file created at {output_file}")
        return True
    except Exception as e:
        logger.error(f"Failed to create Nginx configuration file: {e}")
        return False

def deploy_application(args):
    """Deploy the application to production"""
    logger.info("Starting deployment process")
    
    # Load configuration
    config = load_config(args.config)
    
    # Check dependencies
    if not check_dependencies():
        logger.error("Deployment failed: Missing dependencies")
        return False
    
    # Backup database
    db_path = config.get("database", "path")
    backup_dir = config.get("database", "backup_dir")
    if not backup_database(db_path, backup_dir):
        if args.force:
            logger.warning("Continuing deployment despite database backup failure")
        else:
            logger.error("Deployment failed: Database backup failed")
            return False
    
    # Create deployment directory structure
    os.makedirs("deployment", exist_ok=True)
    os.makedirs("deployment/config", exist_ok=True)
    
    # Create service files
    if args.systemd:
        create_systemd_service(config, "deployment/config/insider-trading.service")
    
    if args.nginx:
        create_nginx_config(config, "deployment/config/insider-trading.nginx.conf")
    
    # Create deployment script
    deploy_script = """#!/bin/bash
set -e

echo "Deploying Insider Trading Application..."

# Stop existing service if running
if systemctl is-active --quiet insider-trading; then
    echo "Stopping existing service..."
    sudo systemctl stop insider-trading
fi

# Copy service file
if [ -f config/insider-trading.service ]; then
    echo "Installing systemd service..."
    sudo cp config/insider-trading.service /etc/systemd/system/
    sudo systemctl daemon-reload
fi

# Copy Nginx config
if [ -f config/insider-trading.nginx.conf ]; then
    echo "Installing Nginx configuration..."
    sudo cp config/insider-trading.nginx.conf /etc/nginx/sites-available/insider-trading
    sudo ln -sf /etc/nginx/sites-available/insider-trading /etc/nginx/sites-enabled/
    sudo nginx -t && sudo systemctl reload nginx
fi

# Start service
echo "Starting service..."
sudo systemctl enable insider-trading
sudo systemctl start insider-trading

echo "Deployment completed successfully!"
"""
    
    try:
        with open("deployment/deploy.sh", 'w') as f:
            f.write(deploy_script)
        os.chmod("deployment/deploy.sh", 0o755)
        logger.info("Deployment script created at deployment/deploy.sh")
    except Exception as e:
        logger.error(f"Failed to create deployment script: {e}")
        return False
    
    # Create Windows batch file for deployment
    deploy_batch = """@echo off
echo Deploying Insider Trading Application...

REM Create directories
if not exist "C:\\InsiderTrading" mkdir "C:\\InsiderTrading"
if not exist "C:\\InsiderTrading\\logs" mkdir "C:\\InsiderTrading\\logs"
if not exist "C:\\InsiderTrading\\backups" mkdir "C:\\InsiderTrading\\backups"

REM Copy application files
echo Copying application files...
xcopy /E /Y ".\\*" "C:\\InsiderTrading\\"

REM Create Windows service using NSSM (if available)
where nssm >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Installing as Windows service...
    nssm install InsiderTrading "C:\\InsiderTrading\\run_production.bat"
    nssm set InsiderTrading DisplayName "Insider Trading Application"
    nssm set InsiderTrading Description "Insider Trading Detection and Analysis Service"
    nssm set InsiderTrading AppDirectory "C:\\InsiderTrading"
    nssm set InsiderTrading AppStdout "C:\\InsiderTrading\\logs\\service.log"
    nssm set InsiderTrading AppStderr "C:\\InsiderTrading\\logs\\service_error.log"
    nssm set InsiderTrading Start SERVICE_AUTO_START
    
    echo Starting service...
    nssm start InsiderTrading
) else (
    echo NSSM not found. Cannot install as service.
    echo Please install NSSM (Non-Sucking Service Manager) to run as a Windows service.
    echo For now, you can run the application manually using run_production.bat
)

echo Deployment completed!
pause
"""
    
    try:
        with open("deployment/deploy.bat", 'w') as f:
            f.write(deploy_batch)
        logger.info("Windows deployment script created at deployment/deploy.bat")
    except Exception as e:
        logger.error(f"Failed to create Windows deployment script: {e}")
        return False
    
    # Create run_production script
    run_script = """#!/bin/bash
# Production startup script
export SQLITE_DB_PATH="{db_path}"
export SECRET_KEY="{secret_key}"
export PORT={port}

echo "Starting Insider Trading Application in production mode..."
exec uvicorn minimal_app:app --host {host} --port {port} --workers {workers} --log-level {log_level}
""".format(
        db_path=config.get("database", "path"),
        secret_key=config.get("security", "secret_key"),
        port=config.get("app", "port"),
        host=config.get("app", "host"),
        workers=config.get("app", "workers"),
        log_level=config.get("app", "log_level")
    )
    
    try:
        with open("run_production.sh", 'w') as f:
            f.write(run_script)
        os.chmod("run_production.sh", 0o755)
        logger.info("Production startup script created at run_production.sh")
    except Exception as e:
        logger.error(f"Failed to create production startup script: {e}")
        return False
    
    # Create Windows batch version
    run_batch = """@echo off
REM Production startup script
set SQLITE_DB_PATH={db_path}
set SECRET_KEY={secret_key}
set PORT={port}

echo Starting Insider Trading Application in production mode...
uvicorn minimal_app:app --host {host} --port {port} --workers {workers} --log-level {log_level}
""".format(
        db_path=config.get("database", "path"),
        secret_key=config.get("security", "secret_key"),
        port=config.get("app", "port"),
        host=config.get("app", "host"),
        workers=config.get("app", "workers"),
        log_level=config.get("app", "log_level")
    )
    
    try:
        with open("run_production.bat", 'w') as f:
            f.write(run_batch)
        logger.info("Windows production startup script created at run_production.bat")
    except Exception as e:
        logger.error(f"Failed to create Windows production startup script: {e}")
        return False
    
    logger.info("Deployment preparation completed successfully")
    logger.info("To deploy on Linux: cd deployment && sudo ./deploy.sh")
    logger.info("To deploy on Windows: deployment\\deploy.bat")
    
    return True

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Insider Trading Application Deployment Tool")
    parser.add_argument("--config", default="production.ini", help="Path to configuration file")
    parser.add_argument("--systemd", action="store_true", help="Generate systemd service file")
    parser.add_argument("--nginx", action="store_true", help="Generate Nginx configuration file")
    parser.add_argument("--force", action="store_true", help="Force deployment even if checks fail")
    args = parser.parse_args()
    
    if deploy_application(args):
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
