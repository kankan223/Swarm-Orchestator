"""Agent Log Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema


class AgentLogResponse(BaseSchema):
    """Schema for agent log response."""
    id: UUID
    event_id: UUID
    agent_name: str = Field(..., max_length=50)
    action: str = Field(..., max_length=100)
    level: str = Field(default="info", pattern="^(debug|info|warning|error|success)$")
    message: Optional[str] = None
    meta_data: Optional[Dict[str, Any]] = None
    duration_ms: Optional[int] = None
    created_at: datetime
