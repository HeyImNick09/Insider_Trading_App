"""
Start Application Script

This script starts both the backend FastAPI server and serves the frontend files.
"""
import os
import subprocess
import threading
import time
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("start_app")

# Constants
BACKEND_PORT = 8000
FRONTEND_PORT = 8080
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend")

def start_backend():
    """Start the FastAPI backend server"""
    logger.info("Starting backend server on port %d...", BACKEND_PORT)
    
    # Use Python executable to run the backend using run_backend.py
    backend_process = subprocess.Popen(
        ["python", "run_backend.py", "--port", str(BACKEND_PORT), "--host", "0.0.0.0", "--reload"],
        env={**os.environ}
    )
    
    # Wait for backend to start
    time.sleep(3)  # Increased wait time to ensure backend is fully started
    
    return backend_process

def start_frontend():
    """Start a simple HTTP server for the frontend"""
    logger.info("Starting frontend server on port %d...", FRONTEND_PORT)
    
    # Change to the frontend directory
    os.chdir(FRONTEND_DIR)
    
    # Create and start the HTTP server
    class CORSHTTPRequestHandler(SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET')
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
            return super().end_headers()
    
    httpd = HTTPServer(('localhost', FRONTEND_PORT), CORSHTTPRequestHandler)
    
    # Start the server in a separate thread
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    return httpd

def open_browser():
    """Open the web browser to the frontend URL"""
    frontend_url = f"http://localhost:{FRONTEND_PORT}"
    logger.info("Opening browser at %s", frontend_url)
    webbrowser.open(frontend_url)

def main():
    """Main function to start the application"""
    print("=" * 80)
    print("Insider Trading Application")
    print("=" * 80)
    print("Starting servers...")
    
    try:
        # Start backend
        backend_process = start_backend()
        logger.info("Backend server started")
        
        # Start frontend
        frontend_server = start_frontend()
        logger.info("Frontend server started")
        
        # Open browser
        time.sleep(1)
        open_browser()
        
        print("\nApplication started successfully!")
        print(f"- Backend API: http://localhost:{BACKEND_PORT}")
        print(f"- Frontend UI: http://localhost:{FRONTEND_PORT}")
        print("\nPress Ctrl+C to stop the servers")
        
        # Keep the main thread running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nShutting down servers...")
        
        # Stop the frontend server
        if 'frontend_server' in locals():
            frontend_server.shutdown()
            logger.info("Frontend server stopped")
        
        # Stop the backend process
        if 'backend_process' in locals():
            backend_process.terminate()
            backend_process.wait()
            logger.info("Backend server stopped")
        
        print("Servers stopped. Goodbye!")
    
    except Exception as e:
        logger.error("Error starting application: %s", str(e))
        print(f"Error starting application: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
