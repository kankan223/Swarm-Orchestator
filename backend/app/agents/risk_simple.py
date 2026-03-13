"""
Simplified Risk Detection Agent for LangGraph Integration
"""

import json
from typing import Dict, List, Any
from datetime import datetime, timedelta
import uuid

async def risk_detection_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Risk Detection Agent - Identifies potential risks in event planning
    Compatible with LangGraph workflow
    """
    print("⚠️ Risk Agent: Starting risk analysis...")
    
    try:
        # Extract data from state
        event = state.get("event", {})
        participants = state.get("participants", [])
        sessions = state.get("schedule", [])
        rooms = state.get("rooms", [])
        
        # Initialize risk flags
        risk_flags = []
        
        # Detect schedule risks
        schedule_risks = detect_schedule_conflicts(sessions)
        risk_flags.extend(schedule_risks)
        
        # Detect capacity risks
        capacity_risks = detect_capacity_issues(sessions, rooms)
        risk_flags.extend(capacity_risks)
        
        # Detect speaker risks
        speaker_risks = detect_speaker_issues(participants, sessions)
        risk_flags.extend(speaker_risks)
        
        # Detect volunteer coverage risks
        volunteer_risks = detect_volunteer_coverage(participants)
        risk_flags.extend(volunteer_risks)
        
        # Add metadata to each risk
        for risk in risk_flags:
            risk["created_at"] = datetime.now().isoformat()
            if "risk_id" not in risk:
                risk["risk_id"] = str(uuid.uuid4())
        
        print(f"✅ Risk Agent: Detected {len(risk_flags)} risk flags")
        
        return {
            "risk_flags": risk_flags,
            "analytics": {
                "total_risks": len(risk_flags),
                "high_risks": len([r for r in risk_flags if r.get("severity") == "HIGH"]),
                "medium_risks": len([r for r in risk_flags if r.get("severity") == "MEDIUM"]),
                "low_risks": len([r for r in risk_flags if r.get("severity") == "LOW"]),
                "risk_categories": list(set(r.get("category", "UNKNOWN") for r in risk_flags))
            }
        }
        
    except Exception as e:
        print(f"❌ Risk Agent Error: {str(e)}")
        return {
            "risk_flags": [],
            "analytics": {
                "error": str(e),
                "total_risks": 0
            }
        }

def detect_schedule_conflicts(sessions: List[Dict]) -> List[Dict]:
    """Detect schedule-related risks"""
    risks = []
    
    # Check for parallel sessions with same audience type
    time_slots = {}
    for session in sessions:
        start_time = session.get("start_time")
        if start_time:
            if start_time not in time_slots:
                time_slots[start_time] = []
            time_slots[start_time].append(session)
    
    for time_slot, slot_sessions in time_slots.items():
        if len(slot_sessions) > 3:  # More than 3 parallel sessions
            risks.append({
                "risk_id": f"schedule_parallel_{time_slot}",
                "category": "SCHEDULE",
                "severity": "MEDIUM",
                "description": f"{len(slot_sessions)} parallel sessions at {time_slot} may split audience",
                "affected_sessions": [s.get("id", "") for s in slot_sessions],
                "recommended_action": "Consider staggering session times or combining similar topics"
            })
    
    return risks

def detect_capacity_issues(sessions: List[Dict], rooms: List[Dict]) -> List[Dict]:
    """Detect capacity-related risks"""
    risks = []
    
    # Create room capacity lookup
    room_capacities = {room.get("name", ""): room.get("capacity", 0) for room in rooms}
    
    for session in sessions:
        expected = session.get("expected_attendance", 0)
        room_name = session.get("room", "")
        
        if room_name in room_capacities:
            capacity = room_capacities[room_name]
            if capacity > 0:
                utilization = expected / capacity
                
                if utilization > 0.95:  # Over 95% capacity
                    risks.append({
                        "risk_id": f"capacity_{session.get('id', '')}",
                        "category": "CAPACITY",
                        "severity": "HIGH",
                        "description": f"Session '{session.get('title', '')}' at {utilization:.0%} capacity - risk of overcrowding",
                        "affected_sessions": [session.get("id", "")],
                        "recommended_action": "Move to larger venue or limit registration"
                    })
                elif utilization > 0.85:  # Over 85% capacity
                    risks.append({
                        "risk_id": f"capacity_{session.get('id', '')}",
                        "category": "CAPACITY", 
                        "severity": "MEDIUM",
                        "description": f"Session '{session.get('title', '')}' at {utilization:.0%} capacity - may feel crowded",
                        "affected_sessions": [session.get("id", "")],
                        "recommended_action": "Monitor registration and consider overflow space"
                    })
    
    return risks

def detect_speaker_issues(participants: List[Dict], sessions: List[Dict]) -> List[Dict]:
    """Detect speaker-related risks"""
    risks = []
    
    # Get speakers
    speakers = [p for p in participants if p.get("role") == "speaker"]
    
    # Check for speakers without sessions (demo data check)
    speaker_ids = {s.get("id", "") for s in speakers}
    session_speakers = {s.get("speaker_id", "") for s in sessions}
    
    unassigned_speakers = speaker_ids - session_speakers
    if unassigned_speakers:
        risks.append({
            "risk_id": "speaker_unassigned",
            "category": "SPEAKER",
            "severity": "MEDIUM",
            "description": f"{len(unassigned_speakers)} speakers not assigned to sessions",
            "affected_sessions": [],
            "recommended_action": "Assign speakers to sessions or confirm availability"
        })
    
    # Check for double-booked speakers (simplified check)
    speaker_sessions = {}
    for session in sessions:
        speaker_id = session.get("speaker_id")
        if speaker_id:
            if speaker_id not in speaker_sessions:
                speaker_sessions[speaker_id] = []
            speaker_sessions[speaker_id].append(session)
    
    for speaker_id, speaker_sessions_list in speaker_sessions.items():
        if len(speaker_sessions_list) > 1:
            # Check for time conflicts (simplified)
            times = [s.get("start_time") for s in speaker_sessions_list]
            if len(set(times)) < len(times):  # Same time slot
                speaker_name = next((p.get("name", "") for p in speakers if p.get("id") == speaker_id), "Unknown")
                risks.append({
                    "risk_id": f"speaker_double_booking_{speaker_id}",
                    "category": "SPEAKER",
                    "severity": "HIGH",
                    "description": f"Speaker {speaker_name} double-booked in same time slot",
                    "affected_sessions": [s.get("id", "") for s in speaker_sessions_list],
                    "recommended_action": "Reschedule one of the sessions"
                })
    
    return risks

def detect_volunteer_coverage(participants: List[Dict]) -> List[Dict]:
    """Detect volunteer coverage risks"""
    risks = []
    
    # Count volunteers
    volunteers = [p for p in participants if p.get("role") == "volunteer"]
    volunteer_count = len(volunteers)
    
    # Minimum coverage requirements
    min_requirements = {
        "registration_desk": 2,
        "session_rooms": 3,
        "info_booth": 1,
        "total_needed": 6
    }
    
    if volunteer_count < min_requirements["total_needed"]:
        risks.append({
            "risk_id": "volunteer_shortage",
            "category": "VOLUNTEER",
            "severity": "HIGH",
            "description": f"Only {volunteer_count} volunteers available, need {min_requirements['total_needed']}",
            "affected_sessions": [],
            "recommended_action": "Recruit more volunteers or adjust coverage schedule"
        })
    
    # Check for specific role coverage (simplified)
    if volunteer_count < min_requirements["registration_desk"]:
        risks.append({
            "risk_id": "volunteer_registration",
            "category": "VOLUNTEER",
            "severity": "MEDIUM",
            "description": f"Insufficient volunteers for registration desk (need {min_requirements['registration_desck']}, have {volunteer_count})",
            "affected_sessions": [],
            "recommended_action": "Prioritize registration desk coverage"
        })
    
    return risks

# Export the agent function
risk_detection_agent = risk_detection_agent
