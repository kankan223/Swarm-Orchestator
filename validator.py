#!/usr/bin/env python3
"""
ELS System Validator - Pre-flight checks for hackathon deployment.
Ensures all required components are available before starting servers.
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from typing import List, Tuple

# Add backend directory to Python path for imports
backend_path = Path(__file__).parent / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=env_path)

class Colors:
    """ANSI color codes for terminal output."""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

def print_status(component: str, status: str, message: str = ""):
    """Print colored status message."""
    if status == "PASS":
        color = Colors.GREEN
        icon = "✓"
    elif status == "FAIL":
        color = Colors.RED
        icon = "✗"
    elif status == "WARN":
        color = Colors.YELLOW
        icon = "⚠"
    else:
        color = Colors.BLUE
        icon = "○"
    
    print(f"{Colors.BOLD}{color}[{status}]{Colors.RESET} {icon} {component}")
    if message:
        print(f"    {Colors.CYAN}{message}{Colors.RESET}")

def check_required_files() -> bool:
    """Check if required files exist."""
    print(f"\n{Colors.MAGENTA}{Colors.BOLD}📁 CHECKING REQUIRED FILES{Colors.RESET}")
    
    # Debug: Show current working directory and paths
    current_dir = Path.cwd()
    print(f"    {Colors.CYAN}Current directory: {current_dir}{Colors.RESET}")
    
    required_files = [
        (".env", "Environment configuration"),
        # ("PRD.md", "Product Requirements Document"),  # Temporarily commented out
        ("frontend/package.json", "Frontend dependencies"),
        ("backend/main.py", "Backend FastAPI entry point"),
    ]
    
    all_good = True
    for file_path, description in required_files:
        full_path = Path(file_path)
        print(f"    {Colors.CYAN}Checking: {full_path}{Colors.RESET}")
        if full_path.exists():
            print_status(description, "PASS", f"Found at {file_path}")
        else:
            print_status(description, "FAIL", f"Missing: {file_path}")
            all_good = False
    
    return all_good

def check_database_connection() -> bool:
    """Test database connection."""
    print(f"\n{Colors.MAGENTA}{Colors.BOLD}🗄️ CHECKING DATABASE CONNECTION{Colors.RESET}")
    
    try:
        # Check if using SQLite or PostgreSQL
        db_url = os.getenv("DATABASE_URL", "")
        
        if db_url.startswith("sqlite"):
            # SQLite database check
            import sqlite3
            db_path = db_url.replace("sqlite+aiosqlite:///", "").replace("sqlite:///", "")
            conn = sqlite3.connect(db_path)
            conn.execute("SELECT 1")
            conn.close()
            print_status("SQLite", "PASS", f"Connection successful to {db_path}")
            return True
        else:
            # PostgreSQL database check
            import psycopg2
            from psycopg2.extensions import connection
            
            # Try to connect using .env database URL
            db_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://els_user:els_password@localhost:5432/els_db")
            
            # Extract connection details
            if db_url.startswith("postgresql+asyncpg://"):
                # Convert to psycopg2 format for testing
                test_url = db_url.replace("postgresql+asyncpg://", "postgresql://")
            else:
                test_url = db_url
            
            # Test connection
            conn = psycopg2.connect(test_url)
            conn.close()
            print_status("PostgreSQL (5432)", "PASS", "Connection successful")
            return True
            
    except ImportError:
        print_status("Database Driver", "FAIL", "Neither SQLite3 nor psycopg2 installed")
        return False
    except Exception as e:
        print_status("Database Connection", "FAIL", f"Connection failed: {str(e)}")
        return False

def check_redis_connection() -> bool:
    """Test Redis connection."""
    print(f"\n{Colors.MAGENTA}{Colors.BOLD}🔴 CHECKING REDIS CONNECTION{Colors.RESET}")
    
    try:
        import redis
        
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        client = redis.from_url(redis_url, socket_connect_timeout=3)
        
        # Test connection
        client.ping()
        client.close()
        print_status("Redis (6379)", "PASS", "Connection successful")
        return True
        
    except ImportError:
        print_status("Redis Driver", "FAIL", "redis not installed")
        return False
    except Exception as e:
        # Make Redis optional - warn but don't fail validation
        print_status("Redis (6379)", "WARN", f"Connection failed: {str(e)}")
        print_status("Redis", "INFO", "Redis is optional for basic functionality")
        return True  # Don't fail validation for Redis

def check_python_dependencies() -> bool:
    """Check if critical Python dependencies are available."""
    print(f"\n{Colors.MAGENTA}{Colors.BOLD}🐍 CHECKING PYTHON DEPENDENCIES{Colors.RESET}")
    
    dependencies = [
        ("fastapi", "FastAPI web framework"),
        ("langgraph", "LangGraph orchestration"),
        ("sqlalchemy", "SQLAlchemy ORM"),
        ("pydantic", "Pydantic validation"),
        ("uvicorn", "Uvicorn ASGI server"),
    ]
    
    all_good = True
    for module, description in dependencies:
        try:
            __import__(module)
            print_status(description, "PASS", f"{module} importable")
        except ImportError:
            print_status(description, "FAIL", f"{module} not importable")
            all_good = False
    
    return all_good

def check_ports() -> bool:
    """Check if required ports are available."""
    print(f"\n{Colors.MAGENTA}{Colors.BOLD}🌐 CHECKING PORT AVAILABILITY{Colors.RESET}")
    
    ports = [
        (3000, "Frontend (Next.js)"),
        (8000, "Backend (FastAPI)"),
        (6379, "Redis"),
        (5432, "PostgreSQL"),
    ]
    
    import socket
    all_good = True
    
    for port, description in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        
        try:
            result = sock.connect_ex(('localhost', port))
            if result == 0:
                print_status(f"Port {port}", "WARN", f"{description} - Already in use")
            else:
                print_status(f"Port {port}", "PASS", f"{description} - Available")
        except Exception:
            print_status(f"Port {port}", "FAIL", f"Cannot check {description}")
            all_good = False
        finally:
            sock.close()
    
    return all_good

def main():
    """Run all system validation checks."""
    print(f"{Colors.CYAN}{Colors.BOLD}")
    print("=" * 60)
    print("🚀 ELS SYSTEM VALIDATOR v1.0")
    print("=" * 60)
    print(f"{Colors.RESET}")
    
    # Run all checks
    checks = [
        ("Required Files", check_required_files),
        ("Python Dependencies", check_python_dependencies),
        ("Database Connection", check_database_connection),
        ("Redis Connection", check_redis_connection),
        ("Port Availability", check_ports),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print_status(check_name, "FAIL", f"Check crashed: {str(e)}")
            results.append((check_name, False))
    
    # Summary
    print(f"\n{Colors.BOLD}{Colors.MAGENTA}")
    print("=" * 60)
    print("📊 VALIDATION SUMMARY")
    print("=" * 60)
    print(f"{Colors.RESET}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for check_name, result in results:
        status = "PASS" if result else "FAIL"
        color = Colors.GREEN if result else Colors.RED
        icon = "✓" if result else "✗"
        print(f"{color}{icon} {check_name}: {status}{Colors.RESET}")
    
    print(f"\n{Colors.BOLD}Overall Status: {passed}/{total} checks passed{Colors.RESET}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 ALL SYSTEMS READY FOR DEPLOYMENT!{Colors.RESET}")
        print(f"{Colors.CYAN}You can safely start the ELS servers.{Colors.RESET}")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ SYSTEM VALIDATION FAILED{Colors.RESET}")
        print(f"{Colors.YELLOW}Please fix the above issues before starting servers.{Colors.RESET}")
        print(f"\n{Colors.CYAN}Press any key to exit...{Colors.RESET}")
        input()
        return 1

if __name__ == "__main__":
    sys.exit(main())
