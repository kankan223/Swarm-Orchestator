"""Event model."""
from sqlalchemy import Column, String, DateTime, Text, Enum
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class EventStatus(str, enum.Enum):
    """Event status enum."""
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Event(BaseModel):
    """Event model."""
    __tablename__ = "events"

    name = Column(String(255), nullable=False)
    description = Column(Text)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    location = Column(String(255))
    status = Column(Enum(EventStatus), default=EventStatus.DRAFT, nullable=False)

    # Relationships
    sessions = relationship("Session", back_populates="event", cascade="all, delete-orphan")
    participants = relationship("Participant", back_populates="event", cascade="all, delete-orphan")
    conflicts = relationship("Conflict", back_populates="event", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="event", cascade="all, delete-orphan")
    agent_logs = relationship("AgentLog", back_populates="event", cascade="all, delete-orphan")
