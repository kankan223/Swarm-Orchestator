"""Test scheduler agent without database dependencies."""
import asyncio
import uuid
from datetime import datetime, timedelta

# Mock emit_log function to avoid DB dependency
async def emit_log(event_id, agent_name, action, message, level="info", duration_ms=None, meta_data=None):
    print(f"[{level.upper()}] {agent_name}: {message}")


# Mock the scheduler agent without DB
async def mock_scheduler_agent(state):
    """Mock scheduler agent for testing."""
    event_id = state.get("event_id")
    sessions = state.get("sessions", [])
    venues = state.get("venues", [])
    
    await emit_log(
        event_id=event_id,
        agent_name="scheduler_agent",
        action="start",
        message="Starting Dynamic Scheduler & Conflict Resolver",
        level="info"
    )
    
    # Simple scheduling logic
    schedule = []
    venue_map = {v["name"]: v for v in venues}
    
    # Assign venues based on capacity
    for session in sessions:
        expected = session.get("expected_attendance", 0)
        
        # Find suitable venue
        best_venue = None
        for venue in venues:
            if venue["capacity"] >= expected:
                if best_venue is None or venue["capacity"] < best_venue["capacity"]:
                    best_venue = venue
        
        if best_venue:
            scheduled_session = {
                "session_id": session["id"],
                "session_name": session["title"],
                "speaker": session.get("speaker"),
                "venue": best_venue["name"],
                "track": session.get("track"),
                "duration_minutes": session.get("duration_minutes", 60)
            }
            schedule.append(scheduled_session)
    
    # Assign time slots
    time_slots = ["09:00", "10:30", "13:00", "14:30", "16:00"]
    event_date = "2026-06-15"
    
    for i, session in enumerate(schedule):
        start_time = f"{event_date}T{time_slots[i % len(time_slots)]}:00"
        duration = session.get("duration_minutes", 60)
        
        # Calculate end time
        start_dt = datetime.fromisoformat(start_time)
        end_dt = start_dt + timedelta(minutes=duration)
        
        session["start_time"] = start_time
        session["end_time"] = end_dt.isoformat()
    
    await emit_log(
        event_id=event_id,
        agent_name="scheduler_agent",
        action="completed",
        message=f"Generated schedule with {len(schedule)} sessions",
        level="success"
    )
    
    # Check for conflicts
    conflicts = []
    speaker_sessions = {}
    
    for session in schedule:
        speaker = session.get("speaker")
        if speaker:
            if speaker not in speaker_sessions:
                speaker_sessions[speaker] = []
            speaker_sessions[speaker].append(session)
    
    for speaker, speaker_sessions_list in speaker_sessions.items():
        if len(speaker_sessions_list) > 1:
            conflicts.append({
                "type": "speaker_double_booking",
                "speaker": speaker,
                "description": f"Speaker {speaker} has multiple sessions"
            })
    
    state["schedule"] = schedule
    state["conflict_log"] = conflicts
    
    return state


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
    
    print("🚀 Testing Scheduler Agent (Mock Version)")
    print(f"Event: {state['event']['name']}")
    print(f"Venues: {len(state['venues'])}")
    print(f"Sessions: {len(state['sessions'])}")
    print(f"Participants: {len(state['participants'])}")
    print()
    
    # Run scheduler agent
    try:
        result_state = await mock_scheduler_agent(state)
        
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
