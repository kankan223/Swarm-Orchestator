"""Test script for scheduler agent."""
import asyncio
import uuid
from datetime import datetime

from app.agents.scheduler import scheduler_agent
from app.db.session import AsyncSessionLocal
from app.models.event import Event, EventStatus
from app.models.participant import Participant, ParticipantRole, ParticipantType
from app.models.session import Session, SessionType, SessionStatus
from app.models.venue import Venue


async def test_scheduler_agent():
    """Test the scheduler agent with demo data."""
    event_id = uuid.uuid4()
    
    # Create test state
    state = {
        "event_id": event_id,
        "event": {
            "id": str(event_id),
            "name": "TechSummit 2026",
            "start_date": "2026-06-15T09:00:00",
            "end_date": "2026-06-15T18:00:00",
            "location": "San Francisco Convention Center"
        },
        "venues": [
            {
                "id": str(uuid.uuid4()),
                "name": "Main Hall",
                "capacity": 500,
                "location": "Level 1"
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Workshop Room A",
                "capacity": 50,
                "location": "Level 2"
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Conference Room B",
                "capacity": 100,
                "location": "Level 3"
            }
        ],
        "participants": [
            {
                "id": str(uuid.uuid4()),
                "name": "Dr. Sarah Chen",
                "email": "sarah.chen@techcorp.com",
                "role": "speaker"
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Prof. Michael Rodriguez",
                "email": "m.rodriguez@university.edu",
                "role": "speaker"
            }
        ],
        "sessions": [
            {
                "id": str(uuid.uuid4()),
                "title": "The Future of AI in Enterprise",
                "description": "Exploring AI transformation",
                "session_type": "keynote",
                "track": "AI/ML",
                "duration_minutes": 90,
                "expected_attendance": 450,
                "speaker": "Dr. Sarah Chen"
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Hands-on Blockchain Development",
                "description": "Build smart contracts",
                "session_type": "workshop",
                "track": "Blockchain",
                "duration_minutes": 120,
                "expected_attendance": 45,
                "speaker": "Prof. Michael Rodriguez"
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Cloud Architecture Best Practices",
                "description": "Scalable cloud patterns",
                "session_type": "talk",
                "track": "Cloud",
                "duration_minutes": 60,
                "expected_attendance": 90,
                "speaker": "Dr. Sarah Chen"
            }
        ]
    }
    
    print("🚀 Testing Scheduler Agent")
    print(f"Event: {state['event']['name']}")
    print(f"Venues: {len(state['venues'])}")
    print(f"Sessions: {len(state['sessions'])}")
    print(f"Participants: {len(state['participants'])}")
    print()
    
    # Run scheduler agent
    try:
        result_state = await scheduler_agent(state)
        
        print("✅ Scheduler agent completed successfully")
        print()
        
        # Display results
        schedule = result_state.get("schedule", [])
        conflicts = result_state.get("conflict_log", [])
        
        print(f"📅 Generated Schedule ({len(schedule)} sessions):")
        for session in schedule:
            print(f"  • {session.get('session_name')}")
            print(f"    Venue: {session.get('venue')}")
            print(f"    Time: {session.get('start_time')} - {session.get('end_time')}")
            print(f"    Speaker: {session.get('speaker')}")
            print()
        
        if conflicts:
            print(f"⚠️  Conflicts Detected ({len(conflicts)}):")
            for conflict in conflicts:
                print(f"  • {conflict.get('description')}")
        else:
            print("✅ No conflicts detected")
            
    except Exception as e:
        print(f"❌ Scheduler agent failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_scheduler_agent())
