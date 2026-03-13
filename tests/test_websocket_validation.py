"""
Swarm Integrity Test Suite - WebSocket Stream Validation
Tests real-time WebSocket communication and data integrity
"""

import asyncio
import websockets
import json
import time
from typing import Dict, List, Optional, Tuple
import threading


class WebSocketValidator:
    """Validate WebSocket streams and real-time data"""
    
    def __init__(self, ws_url: str = "ws://localhost:8000/ws/events"):
        self.ws_url = ws_url
        self.received_messages = []
        self.test_results = []
        
    async def connect_and_listen(self, duration_seconds: int = 10) -> bool:
        """Connect to WebSocket and listen for messages"""
        print(f"\n🔌 Connecting to WebSocket: {self.ws_url}")
        print(f"⏱️  Listening for {duration_seconds} seconds...")
        
        try:
            async with websockets.connect(self.ws_url) as websocket:
                print("✅ WebSocket connection established")
                
                start_time = time.time()
                message_count = 0
                
                while time.time() - start_time < duration_seconds:
                    try:
                        # Wait for message with timeout
                        message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                        
                        # Parse JSON
                        try:
                            data = json.loads(message)
                            self.received_messages.append(data)
                            message_count += 1
                            
                            # Validate message structure
                            validation_result = self.validate_message(data)
                            if validation_result:
                                print(f"📨 Message {message_count}: {validation_result}")
                                self.test_results.append(("Message Structure", "PASSED", validation_result))
                            else:
                                print(f"❌ Message {message_count}: Invalid structure")
                                self.test_results.append(("Message Structure", "FAILED", f"Invalid JSON: {data}"))
                                
                        except json.JSONDecodeError:
                            print(f"❌ Message {message_count}: Invalid JSON format")
                            self.test_results.append(("Message Format", "FAILED", f"Non-JSON message: {message}"))
                            
                    except asyncio.TimeoutError:
                        # No message received in this interval
                        continue
                    except websockets.exceptions.ConnectionClosed:
                        print("❌ WebSocket connection closed unexpectedly")
                        self.test_results.append(("Connection", "FAILED", "Connection closed during test"))
                        break
                
                print(f"📊 Received {message_count} messages in {duration_seconds} seconds")
                return True
                
        except websockets.exceptions.ConnectionRefused:
            print("❌ WebSocket connection refused - Server not running")
            self.test_results.append(("Connection", "FAILED", "Connection refused"))
            return False
        except Exception as e:
            print(f"❌ WebSocket error: {str(e)}")
            self.test_results.append(("Connection", "FAILED", str(e)))
            return False
    
    def validate_message(self, data: Dict) -> Optional[str]:
        """Validate individual WebSocket message structure"""
        if not isinstance(data, dict):
            return None
            
        # Check for agent status messages
        if "type" in data and data.get("type") == "agent_status":
            if "agentId" in data and "updates" in data:
                agent_id = data["agentId"]
                updates = data["updates"]
                
                if "status" in updates:
                    status = updates["status"]
                    return f"Agent Status: {agent_id} -> {status}"
                    
        # Check for swarm state messages
        elif "type" in data and data.get("type") == "swarm_state":
            if "event_id" in data and "status" in data:
                return f"Swarm State: {data['event_id']} -> {data['status']}"
                
        # Check for log messages
        elif "type" in data and data.get("type") == "log":
            if "message" in data and "level" in data:
                return f"Log: {data['level']} - {data['message'][:50]}..."
                
        # Check for approval messages
        elif "type" in data and data.get("type") == "approvals":
            if "approvals" in data:
                return f"Approvals Update: {len(data['approvals'])} items"
        
        # Generic message validation
        if "type" in data:
            return f"Valid Message Type: {data['type']}"
            
        return None
    
    async def trigger_mock_swarm(self) -> None:
        """Trigger a mock swarm to generate WebSocket messages"""
        print("\n🚀 Triggering Mock Swarm for WebSocket testing...")
        
        import aiohttp
        
        try:
            async with aiohttp.ClientSession() as session:
                # Start the swarm
                url = "http://localhost:8000/api/swarm/demo-event/start"
                payload = {"config": {"test_mode": True}}
                
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        print("✅ Mock swarm started successfully")
                        self.test_results.append(("Swarm Trigger", "PASSED", "Mock swarm started"))
                    else:
                        print(f"❌ Failed to start swarm: {response.status}")
                        self.test_results.append(("Swarm Trigger", "FAILED", f"HTTP {response.status}"))
                        
        except Exception as e:
            print(f"❌ Error triggering swarm: {str(e)}")
            self.test_results.append(("Swarm Trigger", "FAILED", str(e)))
    
    def analyze_received_data(self) -> Tuple[str, str]:
        """Analyze all received messages for data integrity"""
        if not self.received_messages:
            return "FAILED", "No messages received during test period"
        
        # Check for required message types
        message_types = set()
        agent_updates = 0
        valid_json_count = 0
        
        for msg in self.received_messages:
            if isinstance(msg, dict) and "type" in msg:
                message_types.add(msg["type"])
                valid_json_count += 1
                
                if msg["type"] == "agent_status" and "agentId" in msg:
                    agent_updates += 1
        
        # Evaluate results
        if valid_json_count == 0:
            return "FAILED", "No valid JSON messages received"
            
        if agent_updates == 0:
            return "FAILED", "No agent status updates received"
            
        # Success criteria
        success_details = f"Received {valid_json_count} valid messages, {agent_updates} agent updates, types: {list(message_types)}"
        
        if agent_updates >= 1 and valid_json_count >= 3:
            return "PASSED", success_details
        else:
            return "FAILED", f"Insufficient data: {success_details}"


async def run_websocket_tests():
    """Run all WebSocket validation tests"""
    print("\n" + "="*60)
    print("🌐 SWARM INTEGRITY TEST SUITE - WEBSOCKET VALIDATION")
    print("="*60)
    
    validator = WebSocketValidator()
    
    # Step 1: Connect and listen for messages
    connection_success = await validator.connect_and_listen(duration_seconds=10)
    
    if not connection_success:
        print("\n❌ WebSocket connection failed - cannot proceed with validation")
        return [("WebSocket Connection", "FAILED", "Connection refused")]
    
    # Step 2: Trigger mock swarm and listen for additional messages
    print("\n🔄 Starting second phase with mock swarm...")
    await validator.trigger_mock_swarm()
    await validator.connect_and_listen(duration_seconds=5)
    
    # Step 3: Analyze received data
    status, details = validator.analyze_received_data()
    test_results = [("WebSocket Data Analysis", status, details)]
    
    # Add all individual test results
    test_results.extend(validator.test_results)
    
    return test_results


def run_websocket_validation():
    """Synchronous wrapper for WebSocket tests"""
    print("🚀 Starting WebSocket Validation Tests...")
    
    try:
        # Run async tests
        results = asyncio.run(run_websocket_tests())
        
        print("\n" + "="*60)
        print("📊 WEBSOCKET VALIDATION RESULTS SUMMARY")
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
            print("🎉 ALL WEBSOCKET TESTS PASSED!")
        else:
            print("⚠️  SOME WEBSOCKET TESTS FAILED - Review above details")
            
        print("="*60)
        
        return results
        
    except Exception as e:
        print(f"❌ WebSocket test suite failed: {str(e)}")
        return [("WebSocket Suite", "FAILED", str(e))]


if __name__ == "__main__":
    # Check for required dependencies
    try:
        import websockets
        import aiohttp
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("Install with: pip install websockets aiohttp")
        exit(1)
    
    run_websocket_validation()
