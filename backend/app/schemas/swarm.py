"""Swarm Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema


class SwarmStartRequest(BaseSchema):
    """Schema for starting swarm execution."""
    event_id: str
    config: Optional[Dict[str, Any]] = Field(default_factory=dict)
    user_id: Optional[str] = None


class SwarmStatusResponse(BaseSchema):
    """Schema for swarm status response."""
    event_id: str
    status: str = Field(..., pattern="^(idle|running|paused|completed|error)$")
    thread_id: Optional[str] = None
    agent_statuses: Dict[str, str]
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    current_step: Optional[str] = None
    pending_approvals: int = 0


class AgentStatusUpdate(BaseSchema):
    """Schema for agent status update."""
    agent_name: str
    status: str = Field(..., pattern="^(idle|running|processing|waiting|error|completed)$")
    message: Optional[str] = None
    timestamp: datetime


class SwarmState(BaseSchema):
    """Shared state schema for LangGraph."""
    event_id: str  # Changed from UUID to str for consistency
    event: Optional[Dict[str, Any]] = None
    participants: List[Dict[str, Any]] = []
    sessions: List[Dict[str, Any]] = []
    venues: List[Dict[str, Any]] = []
    schedule: List[Dict[str, Any]] = []
    social_posts: List[Dict[str, Any]] = []
    email_queue: List[Dict[str, Any]] = []
    pending_approvals: List[Dict[str, Any]] = []
    pending_notifications: List[Dict[str, Any]] = []
    conflict_log: List[Dict[str, Any]] = []
    risk_flags: List[Dict[str, Any]] = []
    agent_logs: List[Dict[str, Any]] = []
    agent_status: Dict[str, str] = {}
