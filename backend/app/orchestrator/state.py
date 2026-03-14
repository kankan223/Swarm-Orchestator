"""LangGraph orchestration state management."""
from typing import Dict, List, Any, Optional
from uuid import UUID
from datetime import datetime
from dataclasses import dataclass


@dataclass
class EventDetails:
    id: str
    name: str
    description: str
    start_date: str
    end_date: str
    location: str


@dataclass
class Participant:
    id: str
    name: str
    email: str
    role: str
    participant_type: str
    preferences: Dict[str, Any]
    availability: Dict[str, Any]


@dataclass
class Session:
    id: str
    title: str
    description: str
    session_type: str
    track: str
    duration_minutes: int
    expected_attendance: int
    venue_id: Optional[str] = None
    speaker_id: Optional[str] = None


@dataclass
class Venue:
    id: str
    name: str
    capacity: int
    location: str
    equipment: List[str]
    features: List[str]


@dataclass
class ScheduleEntry:
    session_id: str
    session_name: str
    speaker: Optional[str]
    venue: str
    start_time: str
    end_time: str
    track: str


@dataclass
class EmailTask:
    recipient_email: str
    recipient_name: str
    recipient_role: str
    subject: str
    body: str
    status: str = "pending"
    sent_at: Optional[str] = None
    message_id: Optional[str] = None


@dataclass
class ApprovalItem:
    id: str
    agent_id: str
    action_type: str
    payload: Dict[str, Any]
    created_at: str
    status: str = "pending"
    reviewed_at: Optional[str] = None
    decision: Optional[str] = None
    reason: Optional[str] = None


@dataclass
class AgentLogEntry:
    id: str
    agent_name: str
    action: str
    level: str
    message: str
    created_at: str
    meta_data: Optional[Dict[str, Any]] = None
    duration_ms: Optional[int] = None


@dataclass
class RiskFlag:
    risk_id: str
    category: str
    severity: str
    description: str
    affected_sessions: List[str]
    recommended_action: str
    created_at: str


# Main state structure for LangGraph
from typing import TypedDict, List, Dict, Any, Optional
from datetime import datetime

class EventSwarmState(TypedDict):
    """State structure for LangGraph execution."""
    # Event data
    event_id: str
    event: Dict[str, Any]
    participants: List[Dict[str, Any]]
    sessions: List[Dict[str, Any]]
    rooms: List[Dict[str, Any]]
    
    # Agent outputs
    schedule: List[Dict[str, Any]]
    social_posts: List[Dict[str, Any]]
    email_queue: List[Dict[str, Any]]
    volunteer_schedule: List[Dict[str, Any]]
    analytics: Dict[str, Any]
    
    # System state
    pending_approvals: List[Dict[str, Any]]
    pending_notifications: List[Dict[str, Any]]
    conflict_log: List[Dict[str, Any]]
    risk_flags: List[Dict[str, Any]]
    agent_logs: List[Dict[str, Any]]
    agent_status: Dict[str, str]
    
    # Orchestration
    current_agent: str
    interrupt_reason: Optional[str]
    last_updated: datetime


def build_initial_state(event_id: str, config: Dict[str, Any] = None) -> EventSwarmState:
    """Build initial state for swarm execution."""
    from datetime import datetime
    
    if config is None:
        config = {}
    
    return EventSwarmState(
        # Event data
        event_id=event_id,
        event=config.get("event", {}),
        participants=[],
        sessions=[],
        rooms=[],
        
        # Agent outputs
        schedule=[],
        social_posts=[],
        email_queue=[],
        volunteer_schedule=[],
        analytics={},
        
        # System state
        pending_approvals=[],
        pending_notifications=[],
        conflict_log=[],
        risk_flags=[],
        agent_logs=[],
        agent_status={},
        
        # Orchestration
        current_agent="scheduler",
        interrupt_reason=None,
        last_updated=datetime.now()
    )
