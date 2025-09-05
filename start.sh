#!/bin/bash
echo "Starting Insider Trading Detection Application..."

echo "Step 1: Building and starting Docker containers..."
docker-compose up -d --build

echo "Step 2: Waiting for database to be ready..."
sleep 10

echo "Step 3: Running database migrations..."
docker-compose exec app alembic upgrade head

echo "Step 4: Initializing database with seed data..."
docker-compose exec app python -m app.db.init_db

echo "Step 5: Application is now running!"
echo
echo "Access the API documentation at:"
echo "- Swagger UI: http://localhost:8000/api/v1/docs"
echo "- ReDoc: http://localhost:8000/api/v1/redoc"
echo
echo "Access PgAdmin at:"
echo "- http://localhost:5050"
echo
echo "To stop the application, run: docker-compose down"
echo
