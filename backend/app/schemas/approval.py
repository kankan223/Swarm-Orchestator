"""Approval Pydantic schemas."""
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema, BaseResponseSchema


class ApprovalCreate(BaseSchema):
    """Schema for creating an approval request."""
    approval_type: str = Field(..., pattern="^(email|social_post|schedule_change|venue_change)$")
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    payload: Dict[str, Any]
    requested_by: str
    expires_at: Optional[datetime] = None


class ApprovalResponse(BaseResponseSchema):
    """Schema for approval response."""
    event_id: UUID
    approval_type: str
    status: str
    title: str
    description: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None
    requested_by: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    meta_data: Optional[Dict[str, Any]] = None


class ApprovalDecision(BaseSchema):
    """Schema for approval decision (approve/reject)."""
    approved: bool
    reason: Optional[str] = None
