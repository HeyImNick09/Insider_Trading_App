"""
Combined Start Script for Insider Trading Application

This script starts both the backend API server (test_api_server.py) and the frontend server
in a single command, making it easier to launch the full application.
"""
import os
import sys
import subprocess
import threading
import time
import webbrowser
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("combined_startup.log")
    ]
)
logger = logging.getLogger("combined_start")

# Constants
BACKEND_PORT = 8000
FRONTEND_PORT = 8080
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

def start_backend():
    """Start the backend API server using test_api_server.py"""
    logger.info(f"Starting backend API server on port {BACKEND_PORT}...")
    
    # Use Python executable to run the backend
    backend_process = subprocess.Popen(
        [sys.executable, "test_api_server.py"],
        cwd=PROJECT_ROOT,
        env=os.environ.copy()
    )
    
    # Wait for backend to start
    time.sleep(3)
    
    # Verify backend is running
    try:
        import requests
        health_check_url = f"http://localhost:{BACKEND_PORT}/api/v1/health/"
        logger.info(f"Checking backend health at {health_check_url}")
        response = requests.get(health_check_url, timeout=5)
        if response.status_code == 200:
            logger.info("Backend health check successful")
            data = response.json()
            logger.info(f"API Status: {data.get('status', 'unknown')}")
        else:
            logger.warning(f"Backend health check returned status code {response.status_code}")
    except Exception as e:
        logger.warning(f"Backend health check failed: {str(e)}")
    
    return backend_process

def start_frontend():
    """Start the frontend server using http.server"""
    logger.info(f"Starting frontend server on port {FRONTEND_PORT}...")
    
    # Ensure we're in the project root
    os.chdir(PROJECT_ROOT)
    
    # Ensure frontend directory exists
    if not os.path.exists(FRONTEND_DIR):
        logger.error(f"Frontend directory not found: {FRONTEND_DIR}")
        return None
    
    # Start the HTTP server in the frontend directory
    frontend_process = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(FRONTEND_PORT)],
        cwd=FRONTEND_DIR,
        env=os.environ.copy()
    )
    
    # Wait for frontend to start
    time.sleep(2)
    
    return frontend_process

def open_browser():
    """Open the web browser to the frontend URL"""
    frontend_url = f"http://localhost:{FRONTEND_PORT}"
    logger.info(f"Opening browser at {frontend_url}")
    webbrowser.open(frontend_url)

def main():
    """Main function to start both servers"""
    print("=" * 80)
    print("Insider Trading Application - Combined Startup")
    print("=" * 80)
    print("Starting servers...")
    
    try:
        # Start backend
        backend_process = start_backend()
        if not backend_process:
            logger.error("Failed to start backend server")
            return 1
        logger.info("Backend server started")
        
        # Start frontend
        frontend_process = start_frontend()
        if not frontend_process:
            logger.error("Failed to start frontend server")
            backend_process.terminate()
            return 1
        logger.info("Frontend server started")
        
        # Open browser
        time.sleep(1)
        open_browser()
        
        print("\nApplication started successfully!")
        print(f"- Backend API: http://localhost:{BACKEND_PORT}")
        print(f"- API Documentation: http://localhost:{BACKEND_PORT}/docs")
        print(f"- Frontend UI: http://localhost:{FRONTEND_PORT}")
        print("\nPress Ctrl+C to stop the servers")
        
        # Keep the main thread running
        while True:
            # Check if processes are still running
            if backend_process.poll() is not None:
                logger.error("Backend process has terminated unexpectedly")
                print("\nERROR: Backend process has terminated unexpectedly")
                break
                
            if frontend_process.poll() is not None:
                logger.error("Frontend process has terminated unexpectedly")
                print("\nERROR: Frontend process has terminated unexpectedly")
                break
                
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nShutting down servers...")
        
        # Stop the frontend process
        if 'frontend_process' in locals() and frontend_process:
            frontend_process.terminate()
            try:
                frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                frontend_process.kill()
            logger.info("Frontend server stopped")
        
        # Stop the backend process
        if 'backend_process' in locals() and backend_process:
            backend_process.terminate()
            try:
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend_process.kill()
            logger.info("Backend server stopped")
        
        print("Servers stopped. Goodbye!")
        return 0
    
    except Exception as e:
        logger.error(f"Error starting application: {str(e)}")
        print(f"\nError starting application: {str(e)}")
        
        # Clean up any running processes
        if 'frontend_process' in locals() and frontend_process:
            frontend_process.terminate()
        if 'backend_process' in locals() and backend_process:
            backend_process.terminate()
            
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
