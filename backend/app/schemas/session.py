"""Session Pydantic schemas."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema, BaseResponseSchema


class SessionBase(BaseSchema):
    """Base session schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    session_type: str = Field(..., pattern="^(keynote|talk|panel|workshop|networking)$")
    track: Optional[str] = Field(None, max_length=100)
    duration_minutes: int = Field(default=60, ge=15, le=480)
    expected_attendance: Optional[int] = Field(None, ge=0)


class SessionCreate(SessionBase):
    """Schema for creating a session."""
    venue_id: Optional[UUID] = None
    speaker_ids: List[UUID] = []


class SessionUpdate(BaseSchema):
    """Schema for updating a session."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    session_type: Optional[str] = Field(None, pattern="^(keynote|talk|panel|workshop|networking)$")
    track: Optional[str] = Field(None, max_length=100)
    duration_minutes: Optional[int] = Field(None, ge=15, le=480)
    expected_attendance: Optional[int] = Field(None, ge=0)
    venue_id: Optional[UUID] = None
    speaker_ids: Optional[List[UUID]] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[str] = None


class SessionResponse(BaseResponseSchema, SessionBase):
    """Schema for session response."""
    event_id: UUID
    venue_id: Optional[UUID] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: str
    speakers: List[dict] = []
    venue: Optional[dict] = None
