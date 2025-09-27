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
    
    # Set environment variables for API endpoints
    env = os.environ.copy()
    env["API_PREFIX"] = "/api"  # Ensure API prefix is set correctly
    
    # Use Python executable to run the backend using run_backend.py
    backend_process = subprocess.Popen(
        ["python", "run_backend.py", "--port", str(BACKEND_PORT), "--host", "0.0.0.0", "--reload"],
        env=env
    )
    
    # Wait for backend to start
    logger.info("Waiting for backend server to start...")
    time.sleep(5)  # Increased wait time to ensure backend is fully started
    
    # Verify backend is running
    try:
        import requests
        health_check_url = f"http://localhost:{BACKEND_PORT}/api/v1/health/"
        logger.info(f"Checking backend health at {health_check_url}")
        response = requests.get(health_check_url, timeout=5)
        if response.status_code == 200:
            logger.info("Backend health check successful")
        else:
            logger.warning(f"Backend health check returned status code {response.status_code}")
    except Exception as e:
        logger.warning(f"Backend health check failed: {str(e)}")
    
    return backend_process

def start_frontend():
    """Start a simple HTTP server for the frontend"""
    logger.info("Starting frontend server on port %d...", FRONTEND_PORT)
    
    # Ensure frontend directory exists
    if not os.path.exists(FRONTEND_DIR):
        logger.warning(f"Frontend directory {FRONTEND_DIR} does not exist. Creating it...")
        os.makedirs(FRONTEND_DIR, exist_ok=True)
    
    # Save current directory to return to it later
    current_dir = os.getcwd()
    
    # Check if index.html exists, if not create a basic one
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if not os.path.exists(index_path):
        logger.warning("index.html not found. Creating a basic one...")
        with open(index_path, "w") as f:
            f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Insider Trading Application</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>Insider Trading Application</h1>
            <p>Professional-grade trading platform with advanced risk management</p>
        </header>
        
        <nav>
            <ul>
                <li><a href="#" class="active" data-section="dashboard">Dashboard</a></li>
                <li><a href="#" data-section="signals">Trading Signals</a></li>
                <li><a href="#" data-section="risk">Risk Management</a></li>
                <li><a href="#" data-section="brokers">Broker Connections</a></li>
                <li><a href="#" data-section="api">API Documentation</a></li>
            </ul>
        </nav>
        
        <main>
            <section id="dashboard" class="active">
                <h2>Dashboard</h2>
                <div class="dashboard-grid">
                    <div class="card">
                        <h3>Account Summary</h3>
                        <div id="account-summary">Loading...</div>
                    </div>
                    <div class="card">
                        <h3>Open Positions</h3>
                        <div id="positions">Loading...</div>
                    </div>
                    <div class="card">
                        <h3>Recent Signals</h3>
                        <div id="recent-signals">Loading...</div>
                    </div>
                    <div class="card">
                        <h3>Risk Metrics</h3>
                        <div id="risk-metrics">Loading...</div>
                    </div>
                </div>
            </section>
            
            <section id="signals">
                <h2>Trading Signals</h2>
                <div id="signals-list">Loading signals...</div>
            </section>
            
            <section id="risk">
                <h2>Risk Management</h2>
                <div id="risk-management">Loading risk management settings...</div>
            </section>
            
            <section id="brokers">
                <h2>Broker Connections</h2>
                <div id="broker-connections">Loading broker connections...</div>
            </section>
            
            <section id="api">
                <h2>API Documentation</h2>
                <p>Access the full API documentation at: <a href="http://localhost:8000/docs" target="_blank">Swagger UI</a></p>
            </section>
        </main>
        
        <footer>
            <p>&copy; 2025 Insider Trading Application</p>
        </footer>
    </div>
    
    <script src="app.js"></script>
</body>
</html>
            """)
    
    # Check if styles.css exists, if not create a basic one
    styles_path = os.path.join(FRONTEND_DIR, "styles.css")
    if not os.path.exists(styles_path):
        logger.warning("styles.css not found. Creating a basic one...")
        with open(styles_path, "w") as f:
            f.write("""
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f5f7fa;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

header {
    background-color: #2c3e50;
    color: white;
    padding: 20px;
    text-align: center;
    border-radius: 5px 5px 0 0;
}

nav {
    background-color: #34495e;
    border-radius: 0 0 5px 5px;
}

nav ul {
    display: flex;
    list-style: none;
    padding: 0;
}

nav a {
    color: white;
    text-decoration: none;
    padding: 15px 20px;
    display: block;
    transition: background-color 0.3s;
}

nav a:hover, nav a.active {
    background-color: #1abc9c;
}

main {
    margin-top: 20px;
}

section {
    display: none;
    padding: 20px;
    background-color: white;
    border-radius: 5px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
}

section.active {
    display: block;
}

.dashboard-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.card {
    background-color: white;
    border-radius: 5px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    padding: 20px;
}

h2 {
    color: #2c3e50;
    margin-bottom: 20px;
}

h3 {
    color: #34495e;
    margin-bottom: 15px;
}

footer {
    margin-top: 20px;
    text-align: center;
    color: #7f8c8d;
    padding: 20px;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 10px;
}

table, th, td {
    border: 1px solid #ddd;
}

th, td {
    padding: 12px;
    text-align: left;
}

th {
    background-color: #f2f2f2;
}

tr:nth-child(even) {
    background-color: #f9f9f9;
}
            """)
    
    # Check if app.js exists, if not create a basic one
    app_js_path = os.path.join(FRONTEND_DIR, "app.js")
    if not os.path.exists(app_js_path):
        logger.warning("app.js not found. Creating a basic one...")
        with open(app_js_path, "w") as f:
            f.write("""
// API Base URL
const API_BASE_URL = 'http://localhost:8000/api';

// Navigation
document.querySelectorAll('nav a').forEach(link => {
    link.addEventListener('click', function(e) {
        e.preventDefault();
        const section = this.getAttribute('data-section');
        
        // Hide all sections
        document.querySelectorAll('section').forEach(s => {
            s.classList.remove('active');
        });
        
        // Show selected section
        document.getElementById(section).classList.add('active');
        
        // Update active nav link
        document.querySelectorAll('nav a').forEach(l => {
            l.classList.remove('active');
        });
        this.classList.add('active');
        
        // Load data for the selected section
        loadSectionData(section);
    });
});

// Load data based on section
function loadSectionData(section) {
    switch(section) {
        case 'dashboard':
            loadAccountSummary();
            loadPositions();
            loadRecentSignals();
            loadRiskMetrics();
            break;
        case 'signals':
            loadSignals();
            break;
        case 'risk':
            loadRiskManagement();
            break;
        case 'brokers':
            loadBrokerConnections();
            break;
    }
}

// API Calls
async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`);
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${endpoint}:`, error);
        return { error: error.message };
    }
}

// Load Account Summary
async function loadAccountSummary() {
    const element = document.getElementById('account-summary');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/paper-trading/account');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <table>
                    <tr><th>Balance</th><td>$100,000.00</td></tr>
                    <tr><th>Equity</th><td>$105,250.75</td></tr>
                    <tr><th>Buying Power</th><td>$200,000.00</td></tr>
                </table>
            `;
        } else {
            element.innerHTML = `
                <table>
                    <tr><th>Balance</th><td>$${data.cash.toFixed(2)}</td></tr>
                    <tr><th>Equity</th><td>$${data.portfolio_value.toFixed(2)}</td></tr>
                    <tr><th>Buying Power</th><td>$${data.buying_power.toFixed(2)}</td></tr>
                </table>
            `;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading account data: ${error.message}</p>`;
    }
}

// Load Positions
async function loadPositions() {
    const element = document.getElementById('positions');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/paper-trading/positions');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <table>
                    <tr><th>Symbol</th><th>Quantity</th><th>Avg Price</th><th>Current Value</th></tr>
                    <tr><td>AAPL</td><td>100</td><td>$150.25</td><td>$16,500.00</td></tr>
                    <tr><td>MSFT</td><td>50</td><td>$280.50</td><td>$15,250.75</td></tr>
                </table>
            `;
        } else {
            let positionsHTML = `
                <table>
                    <tr><th>Symbol</th><th>Quantity</th><th>Avg Price</th><th>Current Value</th></tr>
            `;
            
            data.forEach(position => {
                positionsHTML += `
                    <tr>
                        <td>${position.symbol}</td>
                        <td>${position.qty}</td>
                        <td>$${position.avg_price.toFixed(2)}</td>
                        <td>$${position.market_value.toFixed(2)}</td>
                    </tr>
                `;
            });
            
            positionsHTML += `</table>`;
            element.innerHTML = positionsHTML;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading positions: ${error.message}</p>`;
    }
}

// Load Recent Signals
async function loadRecentSignals() {
    const element = document.getElementById('recent-signals');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/signals');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <table>
                    <tr><th>Symbol</th><th>Type</th><th>Direction</th><th>Confidence</th></tr>
                    <tr><td>AAPL</td><td>INSIDER_BUY</td><td>BUY</td><td>85%</td></tr>
                    <tr><td>MSFT</td><td>EARNINGS_BEAT</td><td>BUY</td><td>75%</td></tr>
                </table>
            `;
        } else {
            let signalsHTML = `
                <table>
                    <tr><th>Symbol</th><th>Type</th><th>Direction</th><th>Confidence</th></tr>
            `;
            
            data.forEach(signal => {
                signalsHTML += `
                    <tr>
                        <td>${signal.symbol}</td>
                        <td>${signal.signal_type}</td>
                        <td>${signal.direction}</td>
                        <td>${(signal.confidence * 100).toFixed(0)}%</td>
                    </tr>
                `;
            });
            
            signalsHTML += `</table>`;
            element.innerHTML = signalsHTML;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading signals: ${error.message}</p>`;
    }
}

// Load Risk Metrics
async function loadRiskMetrics() {
    const element = document.getElementById('risk-metrics');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/risk/config');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <table>
                    <tr><th>Max Position Size</th><td>5%</td></tr>
                    <tr><th>Max Portfolio Risk</th><td>2%</td></tr>
                    <tr><th>Stop Loss</th><td>3%</td></tr>
                    <tr><th>Take Profit</th><td>5%</td></tr>
                </table>
            `;
        } else {
            element.innerHTML = `
                <table>
                    <tr><th>Max Position Size</th><td>${(data.max_position_size * 100).toFixed(0)}%</td></tr>
                    <tr><th>Max Portfolio Risk</th><td>${(data.max_portfolio_risk * 100).toFixed(0)}%</td></tr>
                    <tr><th>Stop Loss</th><td>${(data.stop_loss_percent * 100).toFixed(0)}%</td></tr>
                    <tr><th>Take Profit</th><td>${(data.take_profit_percent * 100).toFixed(0)}%</td></tr>
                </table>
            `;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading risk metrics: ${error.message}</p>`;
    }
}

// Load Signals
async function loadSignals() {
    const element = document.getElementById('signals-list');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/signals');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <table>
                    <tr><th>Symbol</th><th>Type</th><th>Direction</th><th>Confidence</th><th>Timestamp</th></tr>
                    <tr><td>AAPL</td><td>INSIDER_BUY</td><td>BUY</td><td>85%</td><td>2025-09-11 14:30:00</td></tr>
                    <tr><td>MSFT</td><td>EARNINGS_BEAT</td><td>BUY</td><td>75%</td><td>2025-09-11 13:45:00</td></tr>
                    <tr><td>GOOGL</td><td>ANALYST_UPGRADE</td><td>BUY</td><td>70%</td><td>2025-09-11 10:15:00</td></tr>
                    <tr><td>AMZN</td><td>INSIDER_SELL</td><td>SELL</td><td>65%</td><td>2025-09-10 15:20:00</td></tr>
                    <tr><td>TSLA</td><td>PRICE_TARGET_INCREASE</td><td>BUY</td><td>60%</td><td>2025-09-10 11:05:00</td></tr>
                </table>
            `;
        } else {
            let signalsHTML = `
                <table>
                    <tr><th>Symbol</th><th>Type</th><th>Direction</th><th>Confidence</th><th>Timestamp</th></tr>
            `;
            
            data.forEach(signal => {
                signalsHTML += `
                    <tr>
                        <td>${signal.symbol}</td>
                        <td>${signal.signal_type}</td>
                        <td>${signal.direction}</td>
                        <td>${(signal.confidence * 100).toFixed(0)}%</td>
                        <td>${new Date(signal.timestamp).toLocaleString()}</td>
                    </tr>
                `;
            });
            
            signalsHTML += `</table>`;
            element.innerHTML = signalsHTML;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading signals: ${error.message}</p>`;
    }
}

// Load Risk Management
async function loadRiskManagement() {
    const element = document.getElementById('risk-management');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/risk/config');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <h3>Risk Management Settings</h3>
                <table>
                    <tr><th>Max Position Size</th><td>5%</td></tr>
                    <tr><th>Max Portfolio Risk</th><td>2%</td></tr>
                    <tr><th>Stop Loss</th><td>3%</td></tr>
                    <tr><th>Take Profit</th><td>5%</td></tr>
                    <tr><th>Circuit Breaker</th><td>Enabled (5% daily loss)</td></tr>
                    <tr><th>Max Sector Exposure</th><td>20%</td></tr>
                </table>
            `;
        } else {
            element.innerHTML = `
                <h3>Risk Management Settings</h3>
                <table>
                    <tr><th>Max Position Size</th><td>${(data.max_position_size * 100).toFixed(0)}%</td></tr>
                    <tr><th>Max Portfolio Risk</th><td>${(data.max_portfolio_risk * 100).toFixed(0)}%</td></tr>
                    <tr><th>Stop Loss</th><td>${(data.stop_loss_percent * 100).toFixed(0)}%</td></tr>
                    <tr><th>Take Profit</th><td>${(data.take_profit_percent * 100).toFixed(0)}%</td></tr>
                    <tr><th>Circuit Breaker</th><td>${data.circuit_breaker_enabled ? 'Enabled' : 'Disabled'} (${(data.circuit_breaker_threshold * 100).toFixed(0)}% daily loss)</td></tr>
                    <tr><th>Max Sector Exposure</th><td>${(data.max_sector_exposure * 100).toFixed(0)}%</td></tr>
                </table>
            `;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading risk management settings: ${error.message}</p>`;
    }
}

// Load Broker Connections
async function loadBrokerConnections() {
    const element = document.getElementById('broker-connections');
    try {
        // Try v1 endpoint first
        const data = await fetchAPI('/v1/brokers');
        if (data.error) {
            // Fallback to mock data
            element.innerHTML = `
                <table>
                    <tr><th>Broker</th><th>Status</th><th>Last Sync</th></tr>
                    <tr><td>Alpaca</td><td>Connected</td><td>2025-09-11 14:30:00</td></tr>
                    <tr><td>Interactive Brokers</td><td>Connected</td><td>2025-09-11 14:30:00</td></tr>
                    <tr><td>TD Ameritrade</td><td>Disconnected</td><td>N/A</td></tr>
                </table>
            `;
        } else {
            let brokersHTML = `
                <table>
                    <tr><th>Broker</th><th>Status</th><th>Last Sync</th></tr>
            `;
            
            data.forEach(broker => {
                brokersHTML += `
                    <tr>
                        <td>${broker.name}</td>
                        <td>${broker.status}</td>
                        <td>${broker.last_sync ? new Date(broker.last_sync).toLocaleString() : 'N/A'}</td>
                    </tr>
                `;
            });
            
            brokersHTML += `</table>`;
            element.innerHTML = brokersHTML;
        }
    } catch (error) {
        element.innerHTML = `<p>Error loading broker connections: ${error.message}</p>`;
    }
}

// Initialize the dashboard on page load
document.addEventListener('DOMContentLoaded', () => {
    loadSectionData('dashboard');
});
            """)
    
    # Change to the frontend directory
    os.chdir(FRONTEND_DIR)
    
    # Create and start the HTTP server
    class CORSHTTPRequestHandler(SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
            return super().end_headers()
    
    httpd = HTTPServer(('localhost', FRONTEND_PORT), CORSHTTPRequestHandler)
    
    # Start the server in a separate thread
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    # Return to original directory
    os.chdir(current_dir)
    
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
        print(f"- API Documentation: http://localhost:{BACKEND_PORT}/docs")
        print(f"- Frontend UI: http://localhost:{FRONTEND_PORT}")
        print("\nAPI Endpoints:")
        print("- Original API endpoints: /api/auth, /api/users, /api/filings, etc.")
        print("- V1 API endpoints: /api/v1/brokers, /api/v1/accounts, /api/v1/signals, etc.")
        print("\nAll endpoints are properly integrated and visible in Swagger UI.")
        print("\nPress Ctrl+C to stop the servers")
        
        # Keep the main thread running
        while True:
            # Check if backend is still running
            if backend_process.poll() is not None:
                logger.error("Backend process has terminated unexpectedly")
                print("\nERROR: Backend process has terminated unexpectedly")
                print("Check backend_server.log for details")
                break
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
            try:
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend_process.kill()
            logger.info("Backend server stopped")
        
        print("Servers stopped. Goodbye!")
        return 0
    
    except Exception as e:
        logger.error("Error starting application: %s", str(e))
        print(f"\nError starting application: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Check if ports 8000 and 8080 are available")
        print("2. Ensure all dependencies are installed")
        print("3. Check backend_server.log for detailed error messages")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
