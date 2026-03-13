"""Participant Pydantic schemas."""
from typing import Optional, List
from uuid import UUID

from pydantic import Field, EmailStr, field_validator

from app.schemas.base import BaseSchema, BaseResponseSchema


class ParticipantBase(BaseSchema):
    """Base participant schema."""
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    role: str = Field(default="attendee", pattern="^(attendee|speaker|volunteer|organizer|sponsor)$")
    participant_type: str = Field(default="in_person", pattern="^(in_person|virtual|hybrid)$")


class ParticipantCreate(ParticipantBase):
    """Schema for creating a participant."""
    preferences: Optional[dict] = None
    availability: Optional[dict] = None


class ParticipantUpdate(BaseSchema):
    """Schema for updating a participant."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    role: Optional[str] = Field(None, pattern="^(attendee|speaker|volunteer|organizer|sponsor)$")
    participant_type: Optional[str] = Field(None, pattern="^(in_person|virtual|hybrid)$")
    preferences: Optional[dict] = None
    availability: Optional[dict] = None


class ParticipantResponse(BaseResponseSchema, ParticipantBase):
    """Schema for participant response."""
    event_id: UUID
    preferences: Optional[dict] = None
    availability: Optional[dict] = None


class ParticipantUploadResponse(BaseSchema):
    """Response for CSV upload operation."""
    total_rows: int
    valid_rows: int
    inserted: int
    errors: List[dict]
    message: str
