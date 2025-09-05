"""
Environment verification script for the Insider Trading Application
"""
import os
import sys
import sqlite3
import importlib
import subprocess
import socket
from pathlib import Path

def print_header(message):
    """Print a header message"""
    print("\n" + "=" * 80)
    print(f" {message}")
    print("=" * 80)

def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python version: {sys.version}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("[FAIL] ERROR: Python 3.8+ is required")
        return False
    print("[PASS] Python version is compatible")
    return True

def check_dependencies():
    """Check required dependencies"""
    print_header("Checking Required Dependencies")
    required_packages = [
        "fastapi",
        "uvicorn",
        "jose",
        "passlib",
        "python-multipart",
        "bcrypt",
        "pydantic"
    ]
    
    all_installed = True
    for package in required_packages:
        try:
            importlib.import_module(package.replace("-", "_"))
            print(f"[PASS] {package} is installed")
        except ImportError:
            print(f"[FAIL] {package} is NOT installed")
            all_installed = False
    
    return all_installed

def check_database():
    """Check SQLite database"""
    print_header("Checking SQLite Database")
    db_path = os.environ.get("SQLITE_DB_PATH", "./insider_trading.db")
    db_file = Path(db_path)
    
    if not db_file.exists():
        print(f"[FAIL] Database file not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        table_names = [table[0] for table in tables]
        
        required_tables = ["users", "insider_filings", "risk_profiles"]
        for table in required_tables:
            if table in table_names:
                print(f"[PASS] Table '{table}' exists")
            else:
                print(f"[FAIL] Table '{table}' does NOT exist")
                return False
        
        # Check admin user
        cursor.execute("SELECT * FROM users WHERE email = 'admin@example.com'")
        admin = cursor.fetchone()
        if admin:
            print("[PASS] Admin user exists")
        else:
            print("[FAIL] Admin user does NOT exist")
            return False
        
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"[FAIL] SQLite error: {e}")
        return False

def check_port_availability():
    """Check if port 8000 is available"""
    print_header("Checking Port Availability")
    port = int(os.environ.get("PORT", 8000))
    
    try:
        # Check if port is in use
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', port))
        if result == 0:
            print(f"[PASS] Port {port} is in use (application may be running)")
            sock.close()
            
            # Try to access the API
            try:
                import requests
                response = requests.get(f"http://localhost:{port}")
                if response.status_code == 200:
                    print(f"[PASS] Application is responding on port {port}")
                else:
                    print(f"[FAIL] Application returned status code {response.status_code}")
            except:
                print(f"[FAIL] Could not connect to application on port {port}")
        else:
            print(f"[FAIL] Port {port} is not in use (application is not running)")
        sock.close()
    except:
        print("[FAIL] Error checking port availability")
    
    return True

def run_verification():
    """Run all verification checks"""
    print_header("INSIDER TRADING APPLICATION ENVIRONMENT VERIFICATION")
    
    checks = [
        check_python_version(),
        check_dependencies(),
        check_database(),
        check_port_availability()
    ]
    
    print_header("VERIFICATION SUMMARY")
    if all(checks):
        print("[PASS] All checks passed! The environment is properly set up.")
        print("You can start the application with: python minimal_app.py")
    else:
        print("[FAIL] Some checks failed. Please address the issues above.")

if __name__ == "__main__":
    run_verification()
