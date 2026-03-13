"""Risk detection agent implementation."""
import json
from typing import Dict, List, Any
from uuid import UUID
from datetime import datetime, timedelta

from app.agents.base import agent_node, AgentIdentity, register_agent, LLMClient
from app.agents.prompts.risk import RISK_DETECTION_SYSTEM_PROMPT, RISK_RESOLUTION_PROMPT


# Register the risk agent
risk_identity = AgentIdentity(
    name="Risk Detection Agent",
    agent_id="risk_agent",
    purpose="Identify and assess potential risks in event planning",
    tools=["llm", "database", "analytics"],
    memory_access=["events", "participants", "sessions", "venues", "conflicts"],
    trigger_conditions=["schedule_generated", "participants_updated", "venue_changed"],
    outputs=["risk_flags", "risk_recommendations"],
    requires_approval=False
)
register_agent(risk_identity)


@agent_node(risk_identity)
async def risk_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Detect and assess event risks."""
    event_id = state.get("event_id")
    event = state.get("event")
    participants = state.get("participants", [])
    sessions = state.get("schedule", [])
    venues = state.get("venues", [])
    
    if not event or not sessions:
        await emit_log(
            event_id=event_id,
            agent_name="risk_agent",
            action="skip",
            message="Insufficient data for risk analysis",
            level="warning"
        )
        return state
    
    # Detect risks using LLM
    risks = await detect_risks(event, participants, sessions, venues, event_id)
    
    if risks:
        await emit_log(
            event_id=event_id,
            agent_name="risk_agent",
            action="risks_detected",
            message=f"Detected {len(risks)} potential risks",
            level="warning",
            meta_data={
                "risk_count": len(risks),
                "high_risks": len([r for r in risks if r.get("severity") == "HIGH"])
            }
        )
        
        # Generate resolution recommendations
        resolutions = await generate_resolutions(risks, venues, event_id)
        
        # Update state with risks and recommendations
        state["risk_flags"] = risks
        if resolutions:
            state["risk_recommendations"] = resolutions.get("resolutions", [])
        
        await emit_log(
            event_id=event_id,
            agent_name="risk_agent",
            action="recommendations_generated",
            message=f"Generated {len(resolutions.get('resolutions', []))} risk resolutions",
            level="info"
        )
    else:
        await emit_log(
            event_id=event_id,
            agent_name="risk_agent",
            action="no_risks",
            message="No significant risks detected",
            level="success"
        )
        state["risk_flags"] = []
    
    return state


async def detect_risks(
    event: Dict,
    participants: List[Dict],
    sessions: List[Dict],
    venues: List[Dict],
    event_id: UUID
) -> List[Dict]:
    """Detect risks using LLM analysis."""
    llm = LLMClient()
    
    # Prepare prompt with full event context
    prompt = f"""{RISK_DETECTION_SYSTEM_PROMPT}

## Event:
{json.dumps(event, indent=2)}

## Participants:
{json.dumps(participants, indent=2)}

## Sessions:
{json.dumps(sessions, indent=2)}

## Venues:
{json.dumps(venues, indent=2)}"""
    
    try:
        response = await llm.call_llm(prompt, max_tokens=2000)
        risks = json.loads(response)
        
        # Add risk IDs if not present
        for i, risk in enumerate(risks):
            if "risk_id" not in risk:
                risk["risk_id"] = f"risk_{i+1:03d}"
        
        return risks
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="risk_agent",
            action="risk_detection_failed",
            message=f"Failed to detect risks: {str(e)}",
            level="error"
        )
        return []


async def generate_resolutions(
    risks: List[Dict],
    venues: List[Dict],
    event_id: UUID
) -> Dict[str, Any]:
    """Generate resolution recommendations for detected risks."""
    if not risks:
        return {}
    
    llm = LLMClient()
    
    # Prepare available resources
    available_resources = {
        "venues": venues,
        "time_slots": generate_available_time_slots(),
        "volunteer_pool": estimate_volunteer_capacity()
    }
    
    prompt = f"""{RISK_RESOLUTION_PROMPT}

## Detected Risks:
{json.dumps(risks, indent=2)}

## Available Resources:
{json.dumps(available_resources, indent=2)}"""
    
    try:
        response = await llm.call_llm(prompt, max_tokens=1500)
        resolutions = json.loads(response)
        return resolutions
        
    except Exception as e:
        await emit_log(
            event_id=event_id,
            agent_name="risk_agent",
            action="resolution_generation_failed",
            message=f"Failed to generate resolutions: {str(e)}",
            level="error"
        )
        return {}


def generate_available_time_slots() -> List[Dict]:
    """Generate list of available time slots for rescheduling."""
    event_date = datetime(2026, 6, 15)
    slots = []
    
    # Morning slots
    for hour in range(9, 12):
        slots.append({
            "time": f"{hour:02d}:00",
            "available": True,
            "duration_minutes": 60
        })
    
    # Afternoon slots
    for hour in range(13, 17):
        slots.append({
            "time": f"{hour:02d}:00",
            "available": True,
            "duration_minutes": 60
        })
    
    return slots


def estimate_volunteer_capacity() -> Dict[str, int]:
    """Estimate volunteer capacity and needs."""
    return {
        "total_volunteers": 5,  # From demo data
        "registration_desk_needed": 2,
        "session_support_needed": 3,
        "info_booth_needed": 1,
        "available_for_reassignment": 1
    }


# Additional risk detection functions for specific categories

def detect_schedule_risks(sessions: List[Dict]) -> List[Dict]:
    """Detect schedule-specific risks."""
    risks = []
    
    # Check for parallel sessions with same topics
    topic_groups = {}
    for session in sessions:
        track = session.get("track", "general")
        if track not in topic_groups:
            topic_groups[track] = []
        topic_groups[track].append(session)
    
    for track, track_sessions in topic_groups.items():
        if len(track_sessions) > 2:
            risks.append({
                "risk_id": f"schedule_{track}",
                "category": "SCHEDULE",
                "severity": "MEDIUM",
                "description": f"{len(track_sessions)} {track} sessions may compete for same audience",
                "affected_sessions": [s.get("session_id") for s in track_sessions],
                "recommended_action": "Consider spreading sessions across different time slots"
            })
    
    return risks


def detect_capacity_risks(sessions: List[Dict], venues: List[Dict]) -> List[Dict]:
    """Detect capacity-related risks."""
    risks = []
    venue_capacities = {v["name"]: v["capacity"] for v in venues}
    
    for session in sessions:
        expected = session.get("expected_attendance", 0)
        venue = session.get("venue")
        
        if venue in venue_capacities:
            capacity = venue_capacities[venue]
            utilization = expected / capacity if capacity > 0 else 0
            
            if utilization > 0.9:  # 90% threshold
                risks.append({
                    "risk_id": f"capacity_{session.get('session_id')}",
                    "category": "CAPACITY",
                    "severity": "HIGH" if utilization > 0.95 else "MEDIUM",
                    "description": f"Session '{session.get('session_name')}' at {utilization:.0%} capacity",
                    "affected_sessions": [session.get("session_id")],
                    "recommended_action": "Move to larger venue or limit registration"
                })
    
    return risks


def detect_speaker_risks(participants: List[Dict], sessions: List[Dict]) -> List[Dict]:
    """Detect speaker-related risks."""
    risks = []
    speakers = [p for p in participants if p.get("role") == "speaker"]
    
    # Check for unconfirmed speakers (demo assumes all confirmed)
    event_date = datetime(2026, 6, 15)
    cutoff_date = event_date - timedelta(days=2)
    
    today = datetime.now()
    if today > cutoff_date:
        for speaker in speakers:
            if not speaker.get("confirmed", True):  # Assuming confirmation field
                risks.append({
                    "risk_id": f"speaker_{speaker.get('id')}",
                    "category": "SPEAKER",
                    "severity": "HIGH",
                    "description": f"Speaker {speaker.get('name')} not confirmed within 48h deadline",
                    "affected_sessions": [],
                    "recommended_action": "Contact speaker immediately or find replacement"
                })
    
    return risks
