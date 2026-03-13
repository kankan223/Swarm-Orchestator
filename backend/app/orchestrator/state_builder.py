"""Build initial state for LangGraph execution."""
from typing import Dict, Any
from uuid import UUID
import asyncio

from app.db.session import AsyncSessionLocal
from app.models.event import Event
from app.models.participant import Participant
from app.models.session import Session
from app.models.venue import Venue


async def build_initial_state(event_id: UUID, config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Build initial state from database for event."""
    
    # Default config if not provided
    if config is None:
        config = {}
    
    async with AsyncSessionLocal() as db:
        # Load event details
        event_result = await db.get(Event, event_id)
        if not event_result:
            raise ValueError(f"Event {event_id} not found")
        
        event_data = {
            "id": str(event_result.id),
            "name": event_result.name,
            "description": event_result.description,
            "start_date": event_result.start_date.isoformat(),
            "end_date": event_result.end_date.isoformat(),
            "location": event_result.location,
            "status": event_result.status.value if hasattr(event_result.status, 'value') else str(event_result.status)
        }
        
        # Load participants
        participants_result = await db.execute(
            "SELECT * FROM participants WHERE event_id = :event_id",
            {"event_id": event_id}
        )
        participants = []
        for row in participants_result:
            participants.append({
                "id": str(row.id),
                "name": row.name,
                "email": row.email,
                "role": row.role.value if hasattr(row.role, 'value') else str(row.role),
                "participant_type": row.participant_type.value if hasattr(row.participant_type, 'value') else str(row.participant_type),
                "preferences": row.preferences or {},
                "availability": row.availability or {}
            })
        
        # Load sessions
        sessions_result = await db.execute(
            "SELECT * FROM sessions WHERE event_id = :event_id",
            {"event_id": event_id}
        )
        sessions = []
        for row in sessions_result:
            sessions.append({
                "id": str(row.id),
                "title": row.title,
                "description": row.description or "",
                "session_type": row.session_type.value if hasattr(row.session_type, 'value') else str(row.session_type),
                "track": row.track or "",
                "duration_minutes": row.duration_minutes,
                "expected_attendance": row.expected_attendance,
                "venue_id": str(row.venue_id) if row.venue_id else None,
                "speaker_id": str(row.speaker_id) if row.speaker_id else None
            })
        
        # Load venues
        venues_result = await db.execute(
            "SELECT * FROM venues WHERE event_id = :event_id",
            {"event_id": event_id}
        )
        venues = []
        for row in venues_result:
            venues.append({
                "id": str(row.id),
                "name": row.name,
                "capacity": row.capacity,
                "location": row.location or "",
                "equipment": row.equipment or [],
                "features": row.features or []
            })
        
        # Build initial state
        initial_state: Dict[str, Any] = {
            "event_id": str(event_id),
            "event": event_data,
            "participants": participants,
            "sessions": sessions,
            "venues": venues,
            "schedule": [],  # Will be populated by scheduler
            "email_queue": [],  # Will be populated by email agent
            "social_posts": [],  # Will be populated by social agent
            "pending_approvals": [],  # Will be populated by agents
            "pending_notifications": [],  # For urgent notifications
            "conflict_log": [],  # Will be populated by scheduler
            "risk_flags": [],  # Will be populated by risk agent
            "agent_logs": [],  # Will be populated during execution
            "agent_status": {
                "scheduler_agent": "idle",
                "email_agent": "idle",
                "social_agent": "idle",
                "volunteer_agent": "idle",
                "risk_agent": "idle",
                "analytics_agent": "idle",
                "approval_gate": "idle"
            },
            "config": config  # Store the configuration passed from frontend
        }
        
        return initial_state


async def save_state_checkpoint(event_id: UUID, state: Dict[str, Any]) -> bool:
    """Save state checkpoint (handled by LangGraph checkpointer)."""
    # In LangGraph, this is handled automatically by the checkpointer
    # This function is for manual checkpointing if needed
    try:
        # Could add manual state persistence here if needed
        return True
    except Exception:
        return False


async def load_state_checkpoint(event_id: UUID) -> Dict[str, Any]:
    """Load state checkpoint (handled by LangGraph checkpointer)."""
    # In LangGraph, this is handled automatically by the checkpointer
    # This function is for manual checkpoint loading if needed
    try:
        # Could add manual state loading here if needed
        return {}
    except Exception:
        return {}
