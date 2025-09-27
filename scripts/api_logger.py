
import sys
import time
import logging
import argparse
import requests
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("api_logger")

def parse_args():
    parser = argparse.ArgumentParser(description='API Request Logger')
    parser.add_argument('--port', type=int, default=8000, help='API server port')
    return parser.parse_args()

def main():
    args = parse_args()
    api_url = f"http://localhost:{args.port}"
    
    print(f"API Logger started - monitoring requests to {api_url}")
    print("Press Ctrl+C to stop")
    
    # Endpoints to monitor
    endpoints = [
        "/api/v1/signals",
        "/api/v1/risk",
        "/api/v1/brokers",
        "/api/v1/status",
        "/docs"
    ]
    
    try:
        while True:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{timestamp}] Checking API endpoints...")
            
            for endpoint in endpoints:
                try:
                    start_time = time.time()
                    response = requests.get(f"{api_url}{endpoint}", timeout=2)
                    elapsed = (time.time() - start_time) * 1000
                    
                    status = response.status_code
                    status_color = "\033[92m" if 200 <= status < 300 else "\033[91m"  # Green for 2xx, Red for others
                    
                    print(f"  {status_color}{status}\033[0m - {endpoint} - {elapsed:.2f}ms")
                except requests.exceptions.RequestException as e:
                    print(f"  \033[91mERROR\033[0m - {endpoint} - {str(e)}")
            
            # Wait before next check
            time.sleep(10)
    except KeyboardInterrupt:
        print("\nAPI Logger stopped")

if __name__ == '__main__':
    main()
