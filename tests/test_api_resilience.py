"""
Swarm Integrity Test Suite - API Resilience Tests
Tests 404/422 error handling and endpoint availability
"""

import requests
import json
import time
from typing import Dict, Tuple, List


class APIResilienceTester:
    """Test API endpoint resilience and error handling"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.timeout = 10
        
    def test_approvals_endpoint_resilience(self) -> Tuple[str, str]:
        """Test /api/approvals/{event_id} endpoint"""
        print("\n🔍 Testing Approvals API Resilience...")
        
        # Test with string event_id (not UUID)
        event_id = "demo-event"
        url = f"{self.base_url}/api/approvals/{event_id}"
        
        try:
            response = self.session.get(url)
            
            if response.status_code == 200:
                # Verify response structure
                data = response.json()
                if "approvals" in data and isinstance(data["approvals"], list):
                    return "PASSED", f"200 OK - Found {len(data['approvals'])} approvals"
                else:
                    return "FAILED", "Invalid response structure - missing 'approvals' list"
                    
            elif response.status_code == 404:
                return "FAILED", f"404 Not Found - Endpoint missing. Route needed: @app.get('/api/approvals/{{event_id}}')"
                
            elif response.status_code == 422:
                return "FAILED", f"422 Validation Error - event_id type mismatch. Ensure endpoint accepts String, not UUID"
                
            else:
                return "FAILED", f"Unexpected status code: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return "FAILED", "Connection refused - Backend server not running"
        except requests.exceptions.Timeout:
            return "FAILED", "Request timeout - Server slow to respond"
        except Exception as e:
            return "FAILED", f"Unexpected error: {str(e)}"
    
    def test_swarm_start_endpoint_resilience(self) -> Tuple[str, str]:
        """Test /api/swarm/{event_id}/start endpoint"""
        print("\n🔍 Testing Swarm Start API Resilience...")
        
        # Test with string event_id (not UUID)
        event_id = "demo-event"
        url = f"{self.base_url}/api/swarm/{event_id}/start"
        payload = {"config": {"test_mode": True}}
        
        try:
            response = self.session.post(url, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "event_id" in data:
                    return "PASSED", f"200 OK - Swarm started: {data['message']}"
                else:
                    return "FAILED", "Invalid response structure"
                    
            elif response.status_code == 404:
                return "FAILED", f"404 Not Found - Endpoint missing. Route needed: @app.post('/api/swarm/{{event_id}}/start')"
                
            elif response.status_code == 422:
                return "FAILED", f"422 Validation Error - event_id type mismatch. Ensure endpoint accepts String, not UUID"
                
            else:
                return "FAILED", f"Unexpected status code: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return "FAILED", "Connection refused - Backend server not running"
        except requests.exceptions.Timeout:
            return "FAILED", "Request timeout - Server slow to respond"
        except Exception as e:
            return "FAILED", f"Unexpected error: {str(e)}"
    
    def test_event_id_type_validation(self) -> Tuple[str, str]:
        """Test that endpoints properly handle string vs UUID event_id"""
        print("\n🔍 Testing Event ID Type Validation...")
        
        # Test with various event_id formats
        test_cases = [
            ("demo-event", "string"),
            ("test-event-123", "string"),
            ("550e8400-e29b-41d4-a716-446655440000", "uuid"),
            ("", "empty"),
        ]
        
        results = []
        
        for event_id, id_type in test_cases:
            try:
                # Test approvals endpoint
                url = f"{self.base_url}/api/approvals/{event_id}"
                response = self.session.get(url)
                
                if id_type == "uuid" and response.status_code == 422:
                    results.append(f"✅ UUID properly rejected (422)")
                elif id_type == "string" and response.status_code in [200, 404]:
                    results.append(f"✅ String properly accepted ({response.status_code})")
                elif id_type == "empty" and response.status_code in [404, 422]:
                    results.append(f"✅ Empty properly handled ({response.status_code})")
                else:
                    results.append(f"⚠️  {id_type} unexpected response: {response.status_code}")
                    
            except Exception as e:
                results.append(f"❌ {id_type} error: {str(e)}")
        
        # Determine overall result
        failed_tests = [r for r in results if "❌" in r or "⚠️" in r]
        
        if not failed_tests:
            return "PASSED", "All event ID type validations correct"
        else:
            return "FAILED", f"Some validations failed: {'; '.join(failed_tests[:3])}"
    
    def generate_route_suggestions(self) -> List[str]:
        """Generate FastAPI route definitions for missing endpoints"""
        suggestions = []
        
        print("\n📝 Generating FastAPI Route Suggestions...")
        
        # Check if approvals endpoint exists
        try:
            response = self.session.get(f"{self.base_url}/api/approvals/test-event")
            if response.status_code == 404:
                suggestions.append("""
# Missing Route - Add to your FastAPI app:
@app.get("/api/approvals/{event_id}")
async def get_approvals(event_id: str):
    '''Get all pending approvals for an event'''
    # Query approvals from database or state
    approvals = get_approvals_for_event(event_id)
    return {"approvals": approvals, "event_id": event_id}
""")
        except:
            pass
            
        # Check if swarm start endpoint exists
        try:
            response = self.session.post(f"{self.base_url}/api/swarm/test-event/start", json={})
            if response.status_code == 404:
                suggestions.append("""
# Missing Route - Add to your FastAPI app:
@app.post("/api/swarm/{event_id}/start")
async def start_swarm(event_id: str, request: dict = Body(...)):
    '''Start swarm execution for an event'''
    # Validate event exists and start workflow
    return {"message": "Swarm started", "event_id": event_id}
""")
        except:
            pass
        
        return suggestions


def run_api_resilience_tests():
    """Run all API resilience tests and return results"""
    print("\n" + "="*60)
    print("🛡️  SWARM INTEGRITY TEST SUITE - API RESILIENCE TESTS")
    print("="*60)
    
    tester = APIResilienceTester()
    test_results = []
    
    # Test approvals endpoint
    status, message = tester.test_approvals_endpoint_resilience()
    test_results.append(("Approvals API", status, message))
    
    # Test swarm start endpoint
    status, message = tester.test_swarm_start_endpoint_resilience()
    test_results.append(("Swarm Start API", status, message))
    
    # Test event ID validation
    status, message = tester.test_event_id_type_validation()
    test_results.append(("Event ID Type Validation", status, message))
    
    # Generate route suggestions if needed
    suggestions = tester.generate_route_suggestions()
    if suggestions:
        print("\n📋 ROUTE SUGGESTIONS:")
        for suggestion in suggestions:
            print(suggestion)
    
    return test_results


if __name__ == "__main__":
    results = run_api_resilience_tests()
    
    print("\n" + "="*60)
    print("📊 API RESILIENCE TEST RESULTS SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, status, details in results:
        if status == "PASSED":
            print(f"✅ {test_name}: PASSED")
            print(f"   📝 {details}")
            passed += 1
        else:
            print(f"❌ {test_name}: {details}")
            failed += 1
    
    print(f"\n📈 RESULTS: {passed} PASSED, {failed} FAILED")
    
    if failed == 0:
        print("🎉 ALL API RESILIENCE TESTS PASSED!")
    else:
        print("⚠️  SOME API TESTS FAILED - Review above details and suggestions")
        
    print("="*60)
