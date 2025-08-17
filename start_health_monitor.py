#!/usr/bin/env python3
"""
Startup script for UNA Bot Health Monitor
Installs dependencies and starts the health monitoring API
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def run_command(command, cwd=None):
    """Run a command and return success status"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True
        )
        print(f"✅ {command}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"Error: {e.stderr}")
        return False

def install_python_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    return run_command("pip install fastapi uvicorn aiohttp")

def install_frontend_dependencies():
    """Install frontend dependencies"""
    dashboard_path = Path("health-dashboard")
    if not dashboard_path.exists():
        print("❌ health-dashboard directory not found")
        return False
    
    print("📦 Installing frontend dependencies...")
    return run_command("npm install", cwd=dashboard_path)

def start_health_api():
    """Start the health monitoring API"""
    print("🚀 Starting Health Monitor API on http://localhost:8000")
    print("📊 API Endpoints:")
    print("   • GET /health - All services health status")
    print("   • GET /health/{service} - Specific service health")
    print("   • GET /metrics - Performance metrics")
    print("   • GET / - API info")
    print()
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "health_monitor:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Health Monitor stopped")

def main():
    """Main startup function"""
    print("🏥 UNA Bot Health Monitor Setup")
    print("=" * 40)
    
    # Install Python dependencies
    if not install_python_dependencies():
        print("❌ Failed to install Python dependencies")
        return
    
    # Install frontend dependencies (optional)
    print("\n🌐 Frontend Setup (optional)")
    if Path("health-dashboard").exists():
        install_frontend_dependencies()
        print("💡 To start the React dashboard:")
        print("   cd health-dashboard && npm start")
        print("   Dashboard will be available at http://localhost:3000")
    else:
        print("ℹ️  Frontend dashboard not found. API-only mode.")
    
    print("\n" + "=" * 40)
    
    # Start the API server
    start_health_api()

if __name__ == "__main__":
    main()