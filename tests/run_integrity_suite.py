"""
Swarm Integrity Test Suite - Main Runner
Orchestrates all integrity tests for Email 2.0, Social 2.0, and Dashboard synchronization
"""

import sys
import os
from pathlib import Path
import time
from typing import List, Tuple

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from test_agents_2_0 import run_agent_tests
from test_api_resilience import run_api_resilience_tests
from test_websocket_validation import run_websocket_validation
from test_database_sync import run_database_sync_tests


class SwarmIntegritySuite:
    """Main test suite orchestrator"""
    
    def __init__(self):
        self.test_modules = {
            "Agent Data-Leak Tests": run_agent_tests,
            "API Resilience Tests": run_api_resilience_tests,
            "WebSocket Validation": run_websocket_validation,
            "Database Sync Tests": run_database_sync_tests
        }
        
    def run_all_tests(self) -> dict:
        """Run all test modules and collect results"""
        print("\n" + "="*80)
        print("🚀 SWARM INTEGRITY TEST SUITE v1.0")
        print("🔍 Testing Email 2.0, Social 2.0, and Dashboard Real-time Synchronization")
        print("="*80)
        
        all_results = {}
        total_passed = 0
        total_failed = 0
        
        for module_name, test_function in self.test_modules.items():
            print(f"\n🔄 Running {module_name}...")
            print("-" * 60)
            
            start_time = time.time()
            
            try:
                results = test_function()
                module_passed = sum(1 for r in results if len(r) > 1 and r[1] == "PASSED")
                module_failed = sum(1 for r in results if len(r) > 1 and r[1] != "PASSED")
                
                all_results[module_name] = {
                    "results": results,
                    "passed": module_passed,
                    "failed": module_failed,
                    "duration": time.time() - start_time
                }
                
                total_passed += module_passed
                total_failed += module_failed
                
            except Exception as e:
                print(f"❌ {module_name} failed with error: {str(e)}")
                all_results[module_name] = {
                    "results": [("Module Error", "FAILED", str(e))],
                    "passed": 0,
                    "failed": 1,
                    "duration": time.time() - start_time
                }
                total_failed += 1
        
        return {
            "modules": all_results,
            "total_passed": total_passed,
            "total_failed": total_failed,
            "total_tests": total_passed + total_failed
        }
    
    def print_summary_report(self, results: dict):
        """Print comprehensive summary report"""
        print("\n" + "="*80)
        print("📊 SWARM INTEGRITY TEST SUITE - FINAL REPORT")
        print("="*80)
        
        print(f"\n📈 OVERALL RESULTS:")
        print(f"   ✅ Passed: {results['total_passed']}")
        print(f"   ❌ Failed: {results['total_failed']}")
        print(f"   📊 Total:  {results['total_tests']}")
        
        success_rate = (results['total_passed'] / results['total_tests'] * 100) if results['total_tests'] > 0 else 0
        print(f"   🎯 Success Rate: {success_rate:.1f}%")
        
        print(f"\n📋 MODULE BREAKDOWN:")
        for module_name, module_data in results["modules"].items():
            status = "✅ PASSED" if module_data["failed"] == 0 else "❌ FAILED"
            print(f"   {status} {module_name}:")
            print(f"      - Tests: {module_data['passed']} passed, {module_data['failed']} failed")
            print(f"      - Duration: {module_data['duration']:.2f}s")
        
        # Critical failures summary
        critical_failures = []
        for module_name, module_data in results["modules"].items():
            for test_result in module_data["results"]:
                if len(test_result) >= 3 and test_result[1] != "PASSED":
                    critical_failures.append(f"{module_name}: {test_result[0]} - {test_result[2]}")
        
        if critical_failures:
            print(f"\n⚠️  CRITICAL FAILURES REQUIRING ATTENTION:")
            for i, failure in enumerate(critical_failures[:5], 1):  # Show top 5
                print(f"   {i}. {failure}")
            if len(critical_failures) > 5:
                print(f"   ... and {len(critical_failures) - 5} more")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if results['total_failed'] == 0:
            print("   🎉 All tests passed! System is ready for production deployment.")
        else:
            print("   🔧 Review failed tests and implement fixes before deployment.")
            
            # Specific recommendations based on failure patterns
            api_failures = sum(1 for m in results["modules"].values() 
                             if any("API" in r[0] and r[1] != "PASSED" for r in m["results"]))
            ws_failures = sum(1 for m in results["modules"].values() 
                             if any("WebSocket" in r[0] and r[1] != "PASSED" for r in m["results"]))
            db_failures = sum(1 for m in results["modules"].values() 
                             if any("Database" in r[0] and r[1] != "PASSED" for r in m["results"]))
            
            if api_failures > 0:
                print("   🌐 Check FastAPI routes and endpoint configurations")
            if ws_failures > 0:
                print("   🔌 Verify WebSocket server and real-time communication")
            if db_failures > 0:
                print("   🗄️  Validate database schema and demo data seeding")
        
        print("\n" + "="*80)
        
        return results['total_failed'] == 0


def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking test dependencies...")
    
    missing_deps = []
    
    # Check Python packages
    try:
        import requests
    except ImportError:
        missing_deps.append("requests")
    
    try:
        import sqlite3
    except ImportError:
        missing_deps.append("sqlite3 (built-in)")
    
    # Check optional dependencies for WebSocket tests
    try:
        import websockets
        import aiohttp
        ws_available = True
    except ImportError:
        ws_available = False
        print("⚠️  WebSocket tests disabled: missing 'websockets' or 'aiohttp'")
        print("   Install with: pip install websockets aiohttp")
    
    if missing_deps:
        print(f"❌ Missing dependencies: {missing_deps}")
        print("Install with: pip install " + " ".join(missing_deps))
        return False
    
    print("✅ All required dependencies available")
    return True


def main():
    """Main entry point"""
    print("🚀 Starting Swarm Integrity Test Suite...")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Run the test suite
    suite = SwarmIntegritySuite()
    results = suite.run_all_tests()
    
    # Print summary
    all_passed = suite.print_summary_report(results)
    
    # Exit with appropriate code
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
