# Combined Start Script Guide

This guide explains how to use the new combined start script to launch both the backend and frontend servers with a single command.

## Overview

The combined start script (`start_combined.py`) launches both:
- The backend API server (test_api_server.py) on port 8000
- The frontend server (HTTP server) on port 8080

This eliminates the need to open multiple terminal windows and run separate commands.

## Usage Options

### Option 1: Using the Batch File (Recommended)

Simply double-click the `start_app_combined.bat` file or run it from the command line:

```
start_app_combined.bat
```

### Option 2: Using Python Directly

Run the Python script directly:

```
python start_combined.py
```

## What the Script Does

1. Starts the backend API server (test_api_server.py)
2. Verifies the backend is running by checking the health endpoint
3. Starts the frontend server in the frontend directory
4. Opens your default web browser to the frontend UI
5. Monitors both servers and reports any issues
6. Handles graceful shutdown when you press Ctrl+C

## Accessing the Application

After starting the script, you can access:

- **Frontend Dashboard**: http://localhost:8080
- **API Documentation**: http://localhost:8000/docs
- **API Health Status**: http://localhost:8000/api/v1/health/

## Troubleshooting

If the combined script fails to start both servers:

1. Check the `combined_startup.log` file for error messages
2. Try starting the servers manually:
   ```
   # Terminal 1 (Backend)
   python test_api_server.py
   
   # Terminal 2 (Frontend)
   cd frontend
   python -m http.server 8080
   ```
3. Ensure ports 8000 and 8080 are not already in use by other applications

## Stopping the Servers

To stop both servers:
1. Press `Ctrl+C` in the terminal where the combined script is running
2. The script will gracefully shut down both the backend and frontend servers
