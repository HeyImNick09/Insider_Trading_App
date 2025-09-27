
import os
import sys
import time
import logging
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("frontend_server")

# Get frontend directory and port from command line arguments
FRONTEND_DIR = sys.argv[1]
FRONTEND_PORT = int(sys.argv[2])

# Change to the frontend directory
os.chdir(FRONTEND_DIR)
logger.info(f"Serving frontend files from {FRONTEND_DIR} on port {FRONTEND_PORT}")

# Track last refresh time to avoid multiple refreshes
last_refresh_time = time.time()
refresh_cooldown = 2  # seconds

class AutoRefreshHTTPRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        return super().end_headers()
    
    def do_GET(self):
        # Inject auto-refresh script into HTML files
        if self.path.endswith('.html') or self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            # Get the file path
            if self.path == '/':
                file_path = os.path.join(FRONTEND_DIR, 'index.html')
            else:
                file_path = os.path.join(FRONTEND_DIR, self.path.lstrip('/'))
            
            try:
                with open(file_path, 'rb') as f:
                    content = f.read().decode('utf-8')
                    
                    # Inject auto-refresh script before closing body tag
                    auto_refresh_script = '''
<script>
// Auto-refresh functionality
(function() {
    let lastUpdate = Date.now();
    
    function checkForUpdates() {
        fetch('/refresh-check?' + Date.now())
            .then(response => response.text())
            .then(data => {
                if (data && data !== lastUpdate.toString()) {
                    console.log('Content updated, refreshing page...');
                    window.location.reload();
                    lastUpdate = Date.now();
                }
            })
            .catch(err => console.error('Error checking for updates:', err));
    }
    
    // Check for updates every 2 seconds
    setInterval(checkForUpdates, 2000);
    console.log('Auto-refresh monitoring active');
})();
</script>
'''
                    
                    if '</body>' in content:
                        content = content.replace('</body>', auto_refresh_script + '\n</body>')
                    else:
                        content += auto_refresh_script
                    
                    self.wfile.write(content.encode('utf-8'))
                    return
            except Exception as e:
                logger.error(f"Error serving {file_path}: {str(e)}")
        
        # Special endpoint for refresh checking
        if self.path.startswith('/refresh-check'):
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(str(int(last_refresh_time)).encode('utf-8'))
            return
            
        # For non-HTML files, use the default handler
        return super().do_GET()

class FileChangeHandler(FileSystemEventHandler):
    def on_modified(self, event):
        global last_refresh_time
        
        # Ignore temporary files and directories
        if event.src_path.endswith(('.swp', '.tmp')) or '__pycache__' in event.src_path:
            return
            
        # Check cooldown to avoid multiple refreshes for the same change
        current_time = time.time()
        if current_time - last_refresh_time < refresh_cooldown:
            return
            
        logger.info(f"File changed: {event.src_path}")
        logger.info("Triggering auto-refresh for all clients")
        last_refresh_time = current_time

# Start the file watcher for auto-refresh
event_handler = FileChangeHandler()
observer = Observer()
observer.schedule(event_handler, FRONTEND_DIR, recursive=True)
observer.start()
logger.info("File watcher started for auto-refresh")

try:
    # Start the HTTP server
    httpd = HTTPServer(('localhost', FRONTEND_PORT), AutoRefreshHTTPRequestHandler)
    logger.info(f"Server started at http://localhost:{FRONTEND_PORT}")
    httpd.serve_forever()
except KeyboardInterrupt:
    logger.info("Shutting down server...")
    observer.stop()
observer.join()
