# Insider Trading Application - Startup Guide

This guide provides step-by-step instructions to get the Insider Trading Application running on your local machine.

## Prerequisites

- Python 3.8+ installed
- Internet connection for package installation
- Administrator privileges (for installing packages)

## Step 1: Install Required Dependencies

Open a command prompt or PowerShell window and run:

```bash
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] python-multipart
```

## Step 2: Start the Application

1. Navigate to the application directory:
   ```bash
   cd C:\Users\nickp\CascadeProjects\Project_8_MASTERWORLDPLAN!!!\NewProkect\insider-trading-app
   ```

2. Run the minimal application:
   ```bash
   python minimal_app.py
   ```

3. You should see output similar to:
   ```
   INFO:     Will watch for changes in these directories: ['C:\\Users\\nickp\\CascadeProjects\\Project_8_MASTERWORLDPLAN!!!\\NewProkect\\insider-trading-app']
   INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
   INFO:     Started reloader process [xxxx] using StatReload
   INFO:     Started server process [xxxx]
   INFO:     Waiting for application startup.
   INFO:     Application startup complete.
   ```

## Step 3: Access the Application

### Option 1: Using a Web Browser

1. Open your web browser (Chrome, Firefox, Edge, etc.)
2. Enter the following URL in the address bar:
   ```
   http://localhost:8000
   ```
3. You should see a JSON response with application status information

### Option 2: Access the API Documentation

1. Open your web browser
2. Enter the following URL in the address bar:
   ```
   http://localhost:8000/docs
   ```
3. This will open the Swagger UI documentation where you can explore and test all API endpoints

## Step 4: Authentication

To access protected endpoints, you need to authenticate:

1. In the Swagger UI (/docs), click on the "Authorize" button or the "POST /token" endpoint
2. Use the following credentials:
   - Username: admin@example.com
   - Password: admin
3. Click "Execute" to get an access token
4. The token will be automatically applied to subsequent API calls in the Swagger UI

## Step 5: Using the API

After authentication, you can use the following endpoints:

1. **GET /users/me** - Get your user information
2. **GET /insider-filings** - Get insider trading filings with optional filters
3. **GET /risk-profile** - Get your risk management profile

## Troubleshooting

### Application Won't Start

1. Check if port 8000 is already in use:
   ```bash
   netstat -ano | findstr :8000
   ```
2. If the port is in use, you can either:
   - Close the application using that port
   - Change the port in minimal_app.py by setting the PORT environment variable:
     ```bash
     set PORT=8080
     python minimal_app.py
     ```

### Can't Access in Browser

1. Verify the application is running (check command prompt output)
2. Try accessing with curl:
   ```bash
   curl http://localhost:8000
   ```
3. Check if your firewall is blocking the connection
4. Try using 127.0.0.1 instead of localhost:
   ```
   http://127.0.0.1:8000
   ```

### Authentication Issues

1. Make sure you're using the correct credentials (admin@example.com / admin)
2. Check if the database file (insider_trading.db) exists and is not corrupted
3. If issues persist, delete the database file and restart the application to recreate it

## Next Steps

After successfully running the application, you can:

1. Add sample data to the insider_filings table
2. Modify risk profiles for different trading strategies
3. Connect to broker APIs for live trading
4. Develop the desktop UI component
