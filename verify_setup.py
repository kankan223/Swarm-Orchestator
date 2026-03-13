#!/usr/bin/env python3
"""
ELS Setup Verification Script
Verifies that all components are ready for demo
"""

import subprocess
import sys
import requests
import time
from pathlib import Path

def check_backend():
    """Check if backend is running."""
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        return response.status_code == 200
    except:
        return False

def check_frontend():
    """Check if frontend is running."""
    try:
        response = requests.get("http://localhost:3000/", timeout=5)
        return response.status_code == 200
    except:
        return False

def check_dependencies():
    """Check if key dependencies are installed."""
    required_modules = [
        "fastapi", "uvicorn", "pydantic", "sqlalchemy", 
        "redis", "langchain", "openai", "chromadb"
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    return missing

def main():
    print("🔍 ELS Setup Verification")
    print("=" * 40)
    
    # Check dependencies
    print("\n📦 Checking Dependencies...")
    missing = check_dependencies()
    if missing:
        print(f"❌ Missing dependencies: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
    else:
        print("✅ All dependencies installed")
    
    # Check backend
    print("\n🔌 Checking Backend...")
    if check_backend():
        print("✅ Backend running on http://localhost:8000")
    else:
        print("❌ Backend not running")
        print("Run: cd backend && python main-demo.py")
    
    # Check frontend
    print("\n🖥️  Checking Frontend...")
    if check_frontend():
        print("✅ Frontend running on http://localhost:3000")
    else:
        print("❌ Frontend not running")
        print("Run: cd frontend && npm run dev")
    
    # Check files
    print("\n📁 Checking Key Files...")
    key_files = [
        "requirements.txt",
        "backend/seed_demo_data.py",
        "backend/app/agents/email_v2.py",
        "backend/app/agents/social_v2.py",
        "frontend/app/dashboard/page.tsx"
    ]
    
    missing_files = []
    for file in key_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing files: {', '.join(missing_files)}")
    else:
        print("✅ All key files present")
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 40)
    
    if not missing and not missing_files and check_backend() and check_frontend():
        print("🎉 SETUP COMPLETE! Ready for demo!")
        print("\n🚀 Demo Steps:")
        print("1. Open: http://localhost:3000/dashboard")
        print("2. Select: 'TechSummit 2026'")
        print("3. Click: 'START SWARM'")
        print("4. Watch: Real-time agent orchestration")
    else:
        print("⚠️  Setup incomplete. Please fix issues above.")
    
    return len(missing) == 0 and len(missing_files) == 0 and check_backend() and check_frontend()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
