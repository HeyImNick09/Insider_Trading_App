#!/bin/bash
echo "Deploying Insider Trading Detection Application to Production..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    echo "Please create a .env file with production settings."
    echo "You can copy .env.example and modify it for production."
    exit 1
fi

echo "Step 1: Pulling latest changes from git repository..."
git pull

echo "Step 2: Building and pushing Docker image..."
read -p "Enter your Docker Hub username: " DOCKERHUB_USERNAME
read -s -p "Enter your Docker Hub password: " DOCKERHUB_PASSWORD
echo
TAG=$(date +"%Y%m%d-%H%M")

echo "Logging in to Docker Hub..."
echo $DOCKERHUB_PASSWORD | docker login -u $DOCKERHUB_USERNAME --password-stdin

echo "Building Docker image with tag: $TAG..."
docker build -t $DOCKERHUB_USERNAME/insider-trading-app:$TAG -t $DOCKERHUB_USERNAME/insider-trading-app:latest .

echo "Pushing Docker image to Docker Hub..."
docker push $DOCKERHUB_USERNAME/insider-trading-app:$TAG
docker push $DOCKERHUB_USERNAME/insider-trading-app:latest

echo "Step 3: Deploying with Docker Compose..."
export DOCKERHUB_USERNAME=$DOCKERHUB_USERNAME
export TAG=$TAG

echo "Stopping existing containers..."
docker-compose -f docker-compose.prod.yml down

echo "Starting new containers..."
docker-compose -f docker-compose.prod.yml up -d

echo "Step 4: Running database migrations..."
docker-compose -f docker-compose.prod.yml exec -T app alembic upgrade head

echo "Step 5: Initializing database with seed data (if needed)..."
read -p "Do you want to initialize the database with seed data? (y/n): " INIT_DB
if [ "$INIT_DB" = "y" ] || [ "$INIT_DB" = "Y" ]; then
    docker-compose -f docker-compose.prod.yml exec -T app python -m app.db.init_db
fi

echo "Step 6: Cleaning up old Docker images..."
docker system prune -f

echo "Deployment completed successfully!"
echo
echo "You can access:"
echo "- API: https://your-domain.com/api/v1"
echo "- API Documentation: https://your-domain.com/api/v1/docs"
echo "- Monitoring: https://your-domain.com/monitoring/ (requires authentication)"
echo
