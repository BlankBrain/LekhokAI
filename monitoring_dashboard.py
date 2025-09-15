#!/usr/bin/env python3
"""
KarigorAI Real-time Monitoring Dashboard
DevOps-Automator's Live Infrastructure Monitor
"""

import requests
import psutil
import time
import os
from datetime import datetime
import threading
import sqlite3
from pathlib import Path

class KarigorAIMonitor:
    def __init__(self):
        self.backend_url = "http://localhost:8000"
        self.frontend_url = "http://localhost:3000"
        self.is_monitoring = False
        
    def check_backend_health(self):
        """Check backend server health"""
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=2)
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "healthy",
                    "version": data.get("version", "unknown"),
                    "authentication": data.get("authentication", "unknown"),
                    "response_time": response.elapsed.total_seconds()
                }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
        
    def check_frontend_health(self):
        """Check frontend server health"""
        try:
            response = requests.get(self.frontend_url, timeout=2)
            return {
                "status": "healthy" if response.status_code in [200, 404] else "unhealthy",
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds()
            }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    def get_system_stats(self):
        """Get system resource usage"""
        return {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "load_avg": os.getloadavg()[0] if hasattr(os, 'getloadavg') else 0
        }
    
    def check_databases(self):
        """Check database health"""
        databases = {"history.db": 0, "lekhok.db": 0}
        
        for db_name in databases.keys():
            if Path(db_name).exists():
                try:
                    conn = sqlite3.connect(db_name)
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table';")
                    databases[db_name] = cursor.fetchone()[0]
                    conn.close()
                except:
                    databases[db_name] = -1
            else:
                databases[db_name] = -1
        
        return databases
    
    def display_status(self):
        """Display real-time status dashboard"""
        os.system('clear' if os.name == 'posix' else 'cls')
        
        print("=" * 80)
        print("🚀 KARIGORAI LIVE INFRASTRUCTURE MONITOR")
        print("=" * 80)
        print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | DevOps-Automator Status")
        print("=" * 80)
        
        # Backend Status
        backend = self.check_backend_health()
        backend_status = "🟢" if backend.get("status") == "healthy" else "🔴"
        print(f"\n🔧 BACKEND SERVER (Port 8000)")
        print(f"   Status: {backend_status} {backend.get('status', 'unknown').upper()}")
        if backend.get("version"):
            print(f"   Version: {backend['version']}")
        if backend.get("authentication"):
            print(f"   Auth: {backend['authentication']}")
        if backend.get("response_time"):
            print(f"   Response Time: {backend['response_time']:.3f}s")
        if backend.get("error"):
            print(f"   Error: {backend['error']}")
        
        # Frontend Status
        frontend = self.check_frontend_health()
        frontend_status = "🟢" if frontend.get("status") == "healthy" else "🔴"
        print(f"\n🎨 FRONTEND SERVER (Port 3000)")
        print(f"   Status: {frontend_status} {frontend.get('status', 'unknown').upper()}")
        if frontend.get("status_code"):
            print(f"   HTTP Status: {frontend['status_code']}")
        if frontend.get("response_time"):
            print(f"   Response Time: {frontend['response_time']:.3f}s")
        if frontend.get("error"):
            print(f"   Error: {frontend['error']}")
        
        # System Resources
        system = self.get_system_stats()
        print(f"\n💻 SYSTEM RESOURCES")
        print(f"   CPU Usage: {system['cpu_percent']:.1f}%")
        print(f"   Memory Usage: {system['memory_percent']:.1f}%")
        print(f"   Disk Usage: {system['disk_percent']:.1f}%")
        if system['load_avg']:
            print(f"   Load Average: {system['load_avg']:.2f}")
        
        # Database Status
        databases = self.check_databases()
        print(f"\n🗄️  DATABASE STATUS")
        for db_name, table_count in databases.items():
            if table_count >= 0:
                print(f"   {db_name}: 🟢 {table_count} tables")
            else:
                print(f"   {db_name}: 🔴 Error/Missing")
        
        # Environment Status
        print(f"\n🔑 ENVIRONMENT")
        api_key_status = "🟢 Set" if os.getenv('GOOGLE_API_KEY') else "🔴 Missing"
        clerk_pub_status = "🟢 Set" if os.getenv('NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY') else "🔴 Missing"
        clerk_secret_status = "🟢 Set" if os.getenv('CLERK_SECRET_KEY') else "🔴 Missing"
        
        print(f"   Google API Key: {api_key_status}")
        print(f"   Clerk Public Key: {clerk_pub_status}")
        print(f"   Clerk Secret Key: {clerk_secret_status}")
        
        print("\n" + "=" * 80)
        print("📊 Press Ctrl+C to stop monitoring")
        print("=" * 80)
    
    def start_monitoring(self, interval=10):
        """Start real-time monitoring"""
        self.is_monitoring = True
        print("Starting KarigorAI Infrastructure Monitor...")
        
        try:
            while self.is_monitoring:
                self.display_status()
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n\n🛑 Monitoring stopped by user")
            self.is_monitoring = False

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    monitor = KarigorAIMonitor()
    
    # Quick status check
    print("Performing initial status check...")
    monitor.display_status()
    
    # Ask if user wants continuous monitoring
    print("\n📊 Would you like to start continuous monitoring? (y/n): ", end="")
    choice = input().strip().lower()
    
    if choice in ['y', 'yes']:
        monitor.start_monitoring(interval=5)
    else:
        print("✅ Single status check completed. Use 'python monitoring_dashboard.py' for continuous monitoring.")