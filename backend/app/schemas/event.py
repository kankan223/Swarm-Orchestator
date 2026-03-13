"""Event Pydantic schemas."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas.base import BaseSchema, BaseResponseSchema


class EventBase(BaseSchema):
    """Base event schema with common fields."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: datetime
    end_date: datetime
    location: Optional[str] = Field(None, max_length=255)


class EventCreate(EventBase):
    """Schema for creating a new event."""
    
    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, end_date: datetime, info) -> datetime:
        """Validate that end_date is after start_date."""
        values = info.data
        if "start_date" in values and end_date <= values["start_date"]:
            raise ValueError("End date must be after start date")
        return end_date


class EventUpdate(BaseSchema):
    """Schema for updating an existing event."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    location: Optional[str] = Field(None, max_length=255)
    status: Optional[str] = None


class EventResponse(BaseResponseSchema, EventBase):
    """Schema for event response with relationships."""
    status: str
    participant_count: int = 0
    session_count: int = 0
    pending_approvals: int = 0


class EventDashboard(BaseSchema):
    """Dashboard summary for an event."""
    event_id: UUID
    event_name: str
    status: str
    agent_statuses: dict
    recent_logs: List[dict]
    pending_approvals_count: int
    participant_stats: dict
    session_count: int
