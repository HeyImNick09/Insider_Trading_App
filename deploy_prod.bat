@echo off
echo Deploying Insider Trading Detection Application to Production...

REM Check if .env file exists
if not exist .env (
    echo Error: .env file not found!
    echo Please create a .env file with production settings.
    echo You can copy .env.example and modify it for production.
    exit /b 1
)

echo Step 1: Pulling latest changes from git repository...
git pull

echo Step 2: Building and pushing Docker image...
set /p DOCKERHUB_USERNAME=Enter your Docker Hub username: 
set /p DOCKERHUB_PASSWORD=Enter your Docker Hub password: 
set TAG=%date:~10,4%%date:~4,2%%date:~7,2%-%time:~0,2%%time:~3,2%
set TAG=%TAG: =0%

echo Logging in to Docker Hub...
docker login -u %DOCKERHUB_USERNAME% -p %DOCKERHUB_PASSWORD%

echo Building Docker image with tag: %TAG%...
docker build -t %DOCKERHUB_USERNAME%/insider-trading-app:%TAG% -t %DOCKERHUB_USERNAME%/insider-trading-app:latest .

echo Pushing Docker image to Docker Hub...
docker push %DOCKERHUB_USERNAME%/insider-trading-app:%TAG%
docker push %DOCKERHUB_USERNAME%/insider-trading-app:latest

echo Step 3: Deploying with Docker Compose...
set DOCKERHUB_USERNAME=%DOCKERHUB_USERNAME%
set TAG=%TAG%

echo Stopping existing containers...
docker-compose -f docker-compose.prod.yml down

echo Starting new containers...
docker-compose -f docker-compose.prod.yml up -d

echo Step 4: Running database migrations...
docker-compose -f docker-compose.prod.yml exec app alembic upgrade head

echo Step 5: Initializing database with seed data (if needed)...
set /p INIT_DB=Do you want to initialize the database with seed data? (y/n): 
if /i "%INIT_DB%"=="y" (
    docker-compose -f docker-compose.prod.yml exec app python -m app.db.init_db
)

echo Step 6: Cleaning up old Docker images...
docker system prune -f

echo Deployment completed successfully!
echo.
echo You can access:
echo - API: https://your-domain.com/api/v1
echo - API Documentation: https://your-domain.com/api/v1/docs
echo - Monitoring: https://your-domain.com/monitoring/ (requires authentication)
echo.
