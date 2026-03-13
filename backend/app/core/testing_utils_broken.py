"""Testing and demo optimization utilities."""
import asyncio
import logging
import json
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from uuid import UUID
from pathlib import Path

logger = logging.getLogger(__name__)


class DemoDataManager:
    """Manage demo data for testing and presentations."""
    
    def __init__(self):
        self.demo_data_path = Path("demo_data")
        self.demo_cache = {}
        self.cache_ttl = 3600  # 1 hour
    
    async def create_techsummit_2026_data(self, db: AsyncSession) -> Dict[str, Any]:
        """Create TechSummit 2026 demo data."""
        from app.core.database_operations import DatabaseOperations
        
        # Create event
        event_data = {
            "name": "TechSummit 2026",
            "description": "Annual technology conference featuring AI, blockchain, and cloud computing innovations",
            "start_date": "2026-06-15T09:00:00",
            "end_date": "2026-06-15T18:00:00",
            "location": "San Francisco Convention Center"
        }
        
        event = await self.db_operations.create_event(db, event_data)
        
        # Create venues
        venues_data = [
            {
                "name": "Main Hall",
                "capacity": 500,
                "location": "Level 1",
                "equipment": ["projector", "sound_system", "stage", "lighting"],
                "features": ["wheelchair_accessible", "live_streaming"]
            },
            {
                "name": "Workshop Room A",
                "capacity": 50,
                "location": "Level 2",
                "equipment": ["whiteboard", "projector", "video_conference"],
                "features": ["wheelchair_accessible"]
            },
            {
                "name": "Conference Room B",
                "capacity": 100,
                "location": "Level 3",
                "equipment": ["projector", "video_conference"],
                "features": ["wheelchair_accessible"]
            },
            {
                "name": "Networking Lounge",
                "capacity": 200,
                "location": "Level 4",
                "equipment": ["catering_area", "high_speed_internet"],
                "features": ["relaxed_seating"]
            }
        ]
        
        for venue_data in venues_data:
            await self.db_operations.create_event(db, {
                **event_data,
                **venue_data
            })
        
        # Create participants
        participants_data = [
            {
                "name": "Dr. Sarah Chen",
                "email": "sarah.chen@techcorp.com",
                "role": "speaker",
                "participant_type": "in_person",
                "preferences": {"dietary": "vegetarian", "av_equipment": True},
                "availability": {"all_days": True}
            },
            {
                "name": "Prof. Michael Rodriguez",
                "email": "m.rodriguez@university.edu",
                "role": "speaker",
                "participant_type": "in_person",
                "preferences": {"travel_assistance": True, "av_equipment": True},
                "availability": {"all_days": True}
            },
            {
                "name": "Lisa Thompson",
                "email": "lisa.thompson@startup.io",
                "role": "speaker",
                "participant_type": "hybrid",
                "preferences": {"remote_setup": True},
                "availability": {"morning_only": True}
            },
            {
                "name": "James Wilson",
                "email": "jwilson@volunteer.org",
                "role": "volunteer",
                "participant_type": "in_person",
                "preferences": {"shift": "morning", "role": "registration_desk"},
                "availability": {"jun_15": True}
            },
            {
                "name": "Emily Davis",
                "email": "emily.davis@volunteer.org",
                "role": "volunteer",
                "participant_type": "in_person",
                "preferences": {"shift": "afternoon", "role": "info_booth"},
                "availability": {"jun_15": True}
            },
            {
                "name": "Alex Johnson",
                "email": "alex.johnson@techfan.com",
                "role": "attendee",
                "participant_type": "in_person",
                "preferences": {"sessions": ["AI", "blockchain"]},
                "availability": {"jun_15": True}
            }
        ]
        
        for participant_data in participants_data:
            await self.db_operations.create_participant_batch(db, participants_data, event.id)
        
        # Create sessions
        sessions_data = [
            {
                "title": "The Future of AI in Enterprise",
                "description": "Exploring how AI is transforming business operations",
                "session_type": "keynote",
                "duration_minutes": 90,
                "expected_attendance": 450,
                "track": "AI/ML"
            },
            {
                "title": "Hands-on Blockchain Development",
                "description": "Build your first smart contract",
                "session_type": "workshop",
                "duration_minutes": 120,
                "expected_attendance": 45,
                "track": "Blockchain"
            },
            {
                "title": "Cloud Architecture Best Practices",
                "description": "Learn scalable cloud design patterns",
                "session_type": "talk",
                "duration_minutes": 60,
                "expected_attendance": 90,
                "track": "Cloud"
            }
            ]
        ]
        
        for session_data in sessions_data:
            await self.db_operations.create_session_with_lock(db, {
                **event_data,
                **session_data
            })
        
        return {
            "event_id": str(event.id),
            "status": "demo_data_created"
        }
    
    async def load_demo_data(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Load demo data from cache or database."""
        cache_key = f"demo_data_{event_id}"
        
        # Try cache first
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        # Load from database if not cached
        try:
            from app.core.database_operations import DatabaseOperations
            
            event = await self.db_operations.get_event(db, UUID(event_id))
            if not event:
                return None
            
            # Get related data
            participants = await self.db_operations.get_participants_with_filters(db, event_id)
            sessions = await self.db_operations.get_participants_with_filters(db, event_id)
            venues = await self.db_operations.get_participants_with_filters(db, event_id)
            
            demo_data = {
                "event": {
                    "id": str(event.id),
                    "name": event.name,
                    "description": event.description,
                    "start_date": event.start_date.isoformat(),
                    "end_date": event.end_date.isoformat(),
                    "location": event.location
                },
                "participants": participants,
                "sessions": sessions,
                "venues": venues
            }
            
            # Cache the result
            await self.cache.set(cache_key, demo_data, ttl=self.cache_ttl)
            return demo_data
            
        except Exception as e:
            logger.error(f"Failed to load demo data for {event_id}: {str(e)}")
            return None
    
    async def reset_demo_data(self, event_id: str) -> bool:
        """Reset demo data for an event."""
        try:
            # Delete cached data
            cache_key = f"demo_data_{event_id}"
            await self.cache.delete(cache_key)
            
            # In real implementation, this would also reset database
            logger.info(f"Reset demo data for event {event_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reset demo data for {event_id}: {str(e)}")
            return False
    
    async def get_demo_scenarios(self) -> List[Dict[str, Any]]:
        """Get predefined demo scenarios."""
        return [
            {
                "name": "TechSummit 2026 - Full Workflow",
                "description": "Complete swarm execution from CSV upload to final schedule",
                "steps": [
                    "Upload participant CSV",
                    "Schedule sessions",
                    "Generate emails",
                    "Detect conflicts",
                    "Resolve conflicts",
                    "Send notifications",
                    "Finalize schedule"
                ],
                "participants": 6,
                "sessions": 5,
                "venues": 4
            },
            {
                "name": "TechSummit 2026 - Quick Demo",
                "description": "Pre-loaded demo data for instant testing",
                "steps": ["Load demo data", "Start swarm", "Monitor execution"],
                "participants": 3,
                "sessions": 2,
                "venues": 2
            },
            {
                "name": "TechSummit 2026 - Conflict Resolution",
                "description": "Test conflict detection and resolution",
                "steps": [
                    "Create conflicting sessions",
                    "Run conflict detection",
                    "Apply resolutions",
                    "Verify results"
                ],
                "participants": 4,
                "sessions": 4,
                "venues": 4
            }
        ]
    
    async def create_test_scenarios(self) -> Dict[str, Any]:
        """Create test scenarios for edge cases."""
        return {
            "empty_database": {
                "name": "Empty Database",
                "description": "Test with no data",
                "expected_behavior": "Graceful error handling",
                "participants": 0,
                "sessions": 0,
                "venues": 0
            },
            "corrupted_data": {
                "name": "Corrupted Data",
                "description": "Test with corrupted data",
                "expected_behavior": "Error detection and recovery",
                "participants": 0,
                "sessions": 0,
                "venues": 0
            },
            "high_load": {
                "name": "High Load Test",
                "description": "Test system under high load",
                "expected_behavior": "Performance degradation handling",
                "participants": 0,
                "sessions": 0,
                "venues": 0
            }
        }


class PerformanceProfiler:
    """Performance profiling for optimization."""
    
    def __init__(self):
        self.profiles = {}
        self.cache = CacheManager()
        self.profile_ttl = 300
    
    @monitor_performance("performance_profiling")
    async def profile_operation(self, operation_name: str, operation_func, *args, **kwargs):
        """Profile a database operation."""
        start_time = time.time()
        
        try:
            result = await operation_func(*args, **kwargs)
            
            # Calculate metrics
            duration = (time.time() - start_time) * 1000  # ms
            
            # Cache the profile result
            profile_data = {
                "operation": operation_name,
                "duration_ms": duration,
                "timestamp": datetime.utcnow().isoformat(),
                "success": True
            }
            
            profile_key = f"profile_{operation_name}"
            await self.cache.set(profile_key, profile_data, ttl=self.profile_ttl)
            
            return result
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.error(f"Operation '{operation_name}' failed after {duration}ms}")
            
            profile_data = {
                "operation": operation_name,
                "duration_ms": duration,
                "timestamp": datetime.utcnow().isoformat(),
                "success": False,
                "error": str(e)
            }
            
            profile_key = f"profile_{operation_name}"
            await self.cache.set(profile_key, profile_data, ttl=self.profile_ttl)
            
            raise e
    
    async def get_operation_profile(self, operation_name: str) -> Optional[Dict[str, Any]]:
        """Get cached operation profile."""
        return await self.cache.get(f"profile_{operation_name}")
    
    async def get_slow_operations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get slow operations from profiles."""
        slow_operations = []
        
        for key in await self.cache.redis_client.keys("profile_*"):
            profile_data = await self.cache.get(key)
            if profile_data and profile_data.get("success", False):
                slow_operations.append(profile_data)
        
        # Sort by duration (slowest first)
        slow_operations.sort(key=lambda x: x["duration_ms"], reverse=True)
        
        return slow_operations
    
    async def analyze_performance(self) -> Dict[str, Any]:
        """Analyze performance data and provide recommendations."""
        slow_operations = await self.get_slow_operations()
        
        if not slow_operations:
            return {
                "status": "optimal",
                "slow_operations": [],
                "recommendations": []
            }
        
        # Analyze patterns
        operation_types = {}
        total_duration = 0
        operation_counts = {}
        
        for op in slow_operations:
            operation_type = op.get("operation", "unknown")
            operation_types[operation_type] = = operation_types.get(operation_type, 0) + 1
            total_duration += op["duration_ms"]
            operation_counts[operation_type] = operation_counts.get(operation_type, 0) + 1
        
        recommendations = []
        
        # Generate recommendations
        if total_duration > 0:
            avg_duration = total_duration / len(slow_operations)
            
            for op in slow_operations:
                if op["duration_ms"] > avg_duration * 2:
                    recommendations.append(f"Optimize {op['operation']} - takes {op['duration_ms']:.2f}ms} (avg: {avg_duration:.2f}ms)")
            
            if len(operation_types.get("database_query", 0)) > 5:
                recommendations.append("Consider adding database indexes for frequently queried tables")
            
            if len(operation_types.get("participant_batch", 0)) > 3:
                recommendations.append("Consider reducing batch size or adding delays between batches")
        
        return {
            "status": "needs_optimization" if recommendations else "optimal",
            "total_operations_analyzed": len(slow_operations),
            "total_duration_ms": total_duration,
            "average_duration_ms": avg_duration if slow_operations else 0,
            "operation_types": operation_counts,
            "recommendations": recommendations
        }


class TestScenarioGenerator:
    """Generate test scenarios for comprehensive testing."""
    
    def __init__(self):
        self.scenarios = []
    
    def add_scenario(self, name: str, description: str, test_data: Dict[str, Any]):
        """Add a test scenario."""
        self.scenarios.append({
            "name": name,
            "description": description,
            "test_data": test_data,
            "created_at": datetime.utcnow().isoformat()
        })
    
    def get_scenario(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a test scenario by name."""
        for scenario in self.scenarios:
            if scenario["name"] == name:
                return scenario
        return None
    
    def get_all_scenarios(self) -> List[Dict[str, Any]]:
        """Get all test scenarios."""
        return self.scenarios
    
    def generate_test_data(self, scenario_name: str) -> Dict[str, Any]:
        """Generate test data for a scenario."""
        scenario = self.get_scenario(scenario_name)
        if not scenario:
            return {}
        
        # Generate mock data based on scenario
        if scenario_name == "empty_database":
            return {"error": "No database connection"}
        elif scenario_name == "corrupted_data":
            return {"error": "Simulated database corruption"}
        elif scenario_name == "high_load":
            return {"load_time": "5.2s", "requests": 100}
        
        return {"generated": True}


# Mock data for testing
class MockDataGenerator:
    """Generate mock data for testing."""
    
    @staticmethod
    def create_large_dataset(size: int = 1000) -> List[Dict[str, Any]]:
        """Create large dataset for performance testing."""
        data = []
        
        for i in range(size):
            data.append({
                "id": str(UUID()),
                "name": f"Item {i}",
                "value": f"Value {i}",
                "created_at": datetime.utcnow().isoformat()
            })
        
        return data
    
    @staticmethod
    def create_conflicting_sessions() -> List[Dict[str, Any]]:
        """Create sessions with conflicts for testing."""
        return [
            {
                "id": str(UUID()),
                "title": "AI Talk 1",
                "venue_id": "venue_1",
                "speaker_id": "speaker_1",
                "start_time": "2026-06-15T10:00:00",
                "end_time": "2026-06-15T11:30:00"
            },
            {
                "id": str(UUID()),
                "title": "AI Talk 2",
                "venue_id": "venue_1",
                "speaker_id": "speaker_1",
                "start_time": "2026-06-15T10:30:00",
                "end_time": "2026-06-15T11:30:00"
            }
        ]
    
    @staticmethod
    def create_concurrent_users() -> int:
        """Simulate concurrent users for load testing."""
        return 50


class MockWebSocketManager:
    """Mock WebSocket manager for testing."""
    
    def __init__(self):
        self.connections = set()
        self.messages = []
    
    async def connect(self, websocket_id: str):
        """Mock WebSocket connection."""
        self.connections.add(websocket_id)
        return f"ws_{websocket_id}"
    
    async def disconnect(self, websocket_id: str):
        """Mock WebSocket disconnection."""
        self.connections.discard(websocket_id)
    
    async def broadcast(self, message: str):
        """Broadcast message to all connected clients."""
        for connection_id in self.connections:
            self.messages.append(f"{datetime.utcnow().isoformat()}: {message}")
        
        self.messages = self.messages[-100:]  # Keep last 100 messages
        return len(self.connections)
    
    def get_messages(self) -> websocket_id: str) -> List[str]:
        """Get messages for a WebSocket connection."""
        return [msg for msg in self.messages if websocket_id in msg]


# Test execution utilities
class TestRunner:
    """Execute and monitor test runs."""
    
    def __init__(self):
        self.test_results = []
        self.current_test = None
    
    @monitor_performance("test_runner")
    async def run_test(
        self,
        test_name: str,
        test_func,
        *args,
        **kwargs
    ) -> Dict[str, Any]:
        """Run a test with performance monitoring."""
        start_time = time.time()
        
        try:
            result = await test_func(*args, **kwargs)
            duration = (time.time() - start_time) * 1000
            
            test_result = {
                "test_name": test_name,
                "status": "passed" if result else "failed",
                "duration_ms": duration,
                "timestamp": datetime.utcnow().isoformat(),
                "result": result,
                "error": str(result) if not result else None
            }
            
            self.test_results.append(test_result)
            return test_result
            
        except Exception as e:
            test_result = {
                "test_name": test_name,
                "status": "error",
                "duration_ms": (time.time() - start_time) * 1000,
                "timestamp": datetime.utcnow().isoformat(),
                "result": None,
                "error": str(e)
            }
            
            self.test_results.append(test_result)
    
    def get_test_results(self) -> List[Dict[str, Any]]:
        """Get all test results."""
        return self.test_results
    
    def get_test_summary(self) -> Dict[str, Any]:
        """Get summary of all test results."""
        if not self.test_results:
            return {"total_tests": 0, "passed": 0, "failed": 0}
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r["status"] == "passed"])
        failed_tests = len([r for r in self.test_results if r["status"] == "failed"])
        
        total_duration = sum(r.get("duration_ms", 0) for r in self.test_results)
        avg_duration = total_duration / total_tests if total_tests > 0 else 0
        
        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "total_duration_ms": total_duration,
            "average_duration_ms": avg_duration,
            "timestamp": datetime.utcnow().isoformat()
        }


# Demo presentation utilities
class PresentationManager:
    """Manage demo presentation data and flow."""
    
    def __init__(self):
        self.presentation_cache = CacheManager()
        self.default_duration = 300  # 5 minutes per slide
        self.auto_advance_interval = 30  # 30 seconds per slide
    
    async def create_presentation(
        self,
        title: str,
        slides: List[Dict[str, Any]],
        event_id: str
    ) -> str:
        """Create a presentation."""
        presentation_id = str(UUID())
        
        presentation_data = {
            "id": presentation_id,
            "title": title,
            "event_id": event_id,
            "slides": slides,
            "created_at": datetime.utcnow().isoformat(),
            "duration_minutes": len(slides) * self.default_duration,
            "current_slide": 0,
            "status": "created",
            "auto_advance": False
        }
        
        # Cache the presentation
        await self.presentation_cache.set(
            f"presentation_{presentation_id}",
            presentation_data,
            ttl=3600  # 1 hour
        )
        
        return str(presentation_id)
    
    async def advance_presentation(self, presentation_id: str) -> bool:
        """Advance to next slide."""
        try:
            presentation_data = await self.presentation_cache.get(f"presentation_{presentation_id}")
            if not presentation_data:
                return False
            
            if presentation_data["current_slide"] >= len(presentation_data["slides"]) - 1:
                return False
            
            presentation_data["current_slide"] += 1
            presentation_data["timestamp"] = datetime.utcnow().isoformat()
            
            # Update cache
            await self.presentation_cache.set(
                f"presentation_{presentation_id}",
                presentation_data,
                ttl=3600
            )
            
            logger.info(f"Advanced presentation {presentation_id} to slide {presentation_data['current_slide']}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to advance presentation {presentation_id}: {str(e)}")
            return False
    
    def get_presentation_status(self, presentation_id: str) -> Optional[Dict[str, Any]]:
        """Get presentation status."""
        return await self.presentation_cache.get(f"presentation_{presentation_id}")


# Cache warming utilities
class CacheWarmer:
    """Warm up cache with common data."""
    
    async def warm_cache(self, keys: List[str]) -> None:
        """Warm up cache with specified keys."""
        for key in keys:
            # In real implementation, this would preload common data
            logger.info(f"Warming cache for key: {key}")
            # Mock implementation
            await asyncio.sleep(0.1)  # Simulate cache warming
