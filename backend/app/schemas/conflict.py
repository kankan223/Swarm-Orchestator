"""Conflict Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema, BaseResponseSchema


class ConflictResponse(BaseResponseSchema):
    """Schema for conflict response."""
    event_id: UUID
    session_id_1: Optional[UUID] = None
    session_id_2: Optional[UUID] = None
    participant_id: Optional[UUID] = None
    conflict_type: str
    severity: str
    status: str
    description: Optional[str] = None
    suggested_resolution: Optional[str] = None
    resolution: Optional[str] = None
    meta_data: Optional[Dict[str, Any]] = None
