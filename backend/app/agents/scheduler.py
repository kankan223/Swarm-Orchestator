"""Scheduler agent implementation."""
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any
from uuid import UUID

from app.agents.base import agent_node, AgentIdentity, register_agent, LLMClient
from app.agents.prompts.scheduler import SCHEDULER_SYSTEM_PROMPT, CONFLICT_RESOLVER_PROMPT


# Register the scheduler agent
scheduler_identity = AgentIdentity(
    name="Dynamic Scheduler & Conflict Resolver",
    agent_id="scheduler_agent",
    purpose="Generate optimal event schedules and resolve conflicts",
    tools=["llm", "database", "conflict_detection"],
    memory_access=["sessions", "venues", "participants", "conflicts"],
    trigger_conditions=["event_created", "participants_uploaded", "conflict_detected"],
    outputs=["schedule", "conflicts", "resolutions"],
    requires_approval=False
)
register_agent(scheduler_identity)


@agent_node(scheduler_identity)
async def scheduler_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Generate schedule and resolve conflicts."""
    event_id = state.get("event_id")
    sessions = state.get("sessions", [])
    venues = state.get("venues", [])
    participants = state.get("participants", [])
    
    if not sessions or not venues:
        await emit_log(
            event_id=event_id,
            agent_name="scheduler_agent",
            action="skip",
            message="No sessions or venues available for scheduling",
            level="warning"
        )
        return state
    
    # Generate initial schedule
    schedule = await generate_schedule(sessions, venues, participants, event_id)
    
    # Detect and resolve conflicts
    conflicts = await detect_conflicts(schedule)
    
    if conflicts:
        await emit_log(
            event_id=event_id,
            agent_name="scheduler_agent",
            action="conflict_detected",
            message=f"Found {len(conflicts)} scheduling conflicts",
            level="warning",
            meta_data={"conflicts": conflicts}
        )
        
        resolutions = await resolve_conflicts(conflicts, schedule, venues)
        
        if resolutions:
            # Apply resolutions
            schedule = apply_resolutions(schedule, resolutions)
            
            await emit_log(
                event_id=event_id,
                agent_name="scheduler_agent",
                action="conflicts_resolved",
                message=f"Resolved {len(resolutions)} conflicts",
                level="success",
                meta_data={"resolutions": resolutions}
            )
    
    # Update state with schedule
    state["schedule"] = schedule
    state["conflict_log"] = conflicts
    
    return state


async def generate_schedule(sessions: List[Dict], venues: List[Dict], participants: List[Dict], event_id: UUID) -> List[Dict]:
    """Generate initial schedule using LLM."""
    llm = LLMClient()
    
    # Prepare prompt with session and venue data
    prompt = f"{SCHEDULER_SYSTEM_PROMPT}\n\n## Sessions:\n{json.dumps(sessions, indent=2)}\n\n## Venues:\n{json.dumps(venues, indent=2)}\n\n## Participants:\n{json.dumps(participants, indent=2)}"
    
    try:
        response = await llm.call_llm(prompt, max_tokens=2000)
        schedule = json.loads(response)
        
        await emit_log(
            event_id=event_id,
            agent_name="scheduler_agent",
            action="schedule_generated",
            message=f"Generated schedule with {len(schedule)} sessions",
            level="info",
            meta_data={"session_count": len(schedule)}
        )
        
        return schedule
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="scheduler_agent",
            action="schedule_failed",
            message=f"Failed to generate schedule: {str(e)}",
            level="error"
        )
        return []


async def detect_conflicts(schedule: List[Dict]) -> List[Dict]:
    """Detect scheduling conflicts."""
    conflicts = []
    
    # Check for speaker double-booking
    speaker_sessions = {}
    for session in schedule:
        speaker = session.get("speaker")
        if speaker:
            if speaker not in speaker_sessions:
                speaker_sessions[speaker] = []
            speaker_sessions[speaker].append(session)
    
    for speaker, sessions_list in speaker_sessions.items():
        if len(sessions_list) > 1:
            for i, session1 in enumerate(sessions_list):
                for session2 in sessions_list[i+1:]:
                    if sessions_overlap(session1, session2):
                        conflicts.append({
                            "type": "speaker_double_booking",
                            "speaker": speaker,
                            "session1": session1,
                            "session2": session2,
                            "description": f"Speaker {speaker} double-booked in overlapping sessions"
                        })
    
    # Check for venue over-capacity
    for session in schedule:
        expected = session.get("expected_attendance", 0)
        venue_name = session.get("venue")
        
        # Find venue capacity (would come from venues data)
        venue_capacities = {
            "Main Hall": 500,
            "Workshop Room A": 50,
            "Conference Room B": 100,
            "Networking Lounge": 200
        }
        
        capacity = venue_capacities.get(venue_name, 0)
        if expected > capacity:
            conflicts.append({
                "type": "over_capacity",
                "session": session,
                "venue": venue_name,
                "expected": expected,
                "capacity": capacity,
                "description": f"Session {session.get('session_name')} exceeds venue capacity"
            })
    
    return conflicts


async def resolve_conflicts(conflicts: List[Dict], schedule: List[Dict], venues: List[Dict]) -> List[Dict]:
    """Resolve conflicts using LLM."""
    if not conflicts:
        return []
    
    llm = LLMClient()
    
    # Prepare available alternatives
    available_slots = generate_alternative_slots(venues)
    
    prompt = f"{CONFLICT_RESOLVER_PROMPT}\n\n## Conflicts:\n{json.dumps(conflicts, indent=2)}\n\n## Current Schedule:\n{json.dumps(schedule, indent=2)}\n\n## Available Slots:\n{json.dumps(available_slots, indent=2)}"
    
    try:
        response = await llm.call_llm(prompt, max_tokens=1500)
        resolutions = json.loads(response)
        return resolutions
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="scheduler_agent",
            action="resolution_failed",
            message=f"Failed to resolve conflicts: {str(e)}",
            level="error"
        )
        return []


def sessions_overlap(session1: Dict, session2: Dict) -> bool:
    """Check if two sessions overlap in time."""
    start1 = datetime.fromisoformat(session1["start_time"])
    end1 = datetime.fromisoformat(session1["end_time"])
    start2 = datetime.fromisoformat(session2["start_time"])
    end2 = datetime.fromisoformat(session2["end_time"])
    
    return not (end1 <= start2 or end2 <= start1)


def generate_alternative_slots(venues: List[Dict]) -> List[Dict]:
    """Generate alternative time slots and venues."""
    slots = []
    base_date = datetime(2026, 6, 15)
    
    # Morning slots
    for hour in range(9, 12):
        for venue in venues:
            slots.append({
                "venue": venue["name"],
                "start_time": base_date.replace(hour=hour, minute=0).isoformat(),
                "end_time": base_date.replace(hour=hour+1, minute=0).isoformat(),
                "available": True
            })
    
    # Afternoon slots
    for hour in range(13, 17):
        for venue in venues:
            slots.append({
                "venue": venue["name"],
                "start_time": base_date.replace(hour=hour, minute=0).isoformat(),
                "end_time": base_date.replace(hour=hour+1, minute=0).isoformat(),
                "available": True
            })
    
    return slots


def apply_resolutions(schedule: List[Dict], resolutions: List[Dict]) -> List[Dict]:
    """Apply conflict resolutions to schedule."""
    updated_schedule = schedule.copy()
    
    for resolution in resolutions:
        session_id = resolution.get("session_id")
        new_venue = resolution.get("new_venue")
        new_start = resolution.get("new_start")
        
        # Find and update the session
        for session in updated_schedule:
            if session.get("session_id") == session_id:
                if new_venue:
                    session["venue"] = new_venue
                if new_start:
                    session["start_time"] = new_start
                    # Update end time based on duration
                    duration = session.get("duration_minutes", 60)
                    start_dt = datetime.fromisoformat(new_start)
                    session["end_time"] = (start_dt + timedelta(minutes=duration)).isoformat()
                break
    
    return updated_schedule
