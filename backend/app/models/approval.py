"""Approval (Human-in-the-Loop) model."""
from sqlalchemy import Column, String, Text, Enum, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class ApprovalType(str, enum.Enum):
    """Type of approval required."""
    SCHEDULE_CHANGE = "schedule_change"
    SPEAKER_ASSIGNMENT = "speaker_assignment"
    EMAIL_SEND = "email_send"
    SOCIAL_POST = "social_post"
    BULK_OPERATION = "bulk_operation"


class ApprovalStatus(str, enum.Enum):
    """Approval status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class Approval(BaseModel):
    """Human approval gate model."""
    __tablename__ = "approvals"

    event_id = Column(ForeignKey("events.id"), nullable=False)
    approval_type = Column(Enum(ApprovalType), nullable=False)
    status = Column(Enum(ApprovalStatus), default=ApprovalStatus.PENDING)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    payload = Column(JSON)  # The data being approved (schedule change, etc.)
    requested_by = Column(String(100))  # Agent name
    approved_by = Column(String(100))  # User who approved
    approved_at = Column(DateTime)
    expires_at = Column(DateTime)  # When approval request expires
    meta_data = Column(JSON)  # Renamed from metadata (reserved)

    # Relationships
    event = relationship("Event", back_populates="approvals")
