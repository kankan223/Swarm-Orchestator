"""Session model."""
from sqlalchemy import Column, String, DateTime, Text, Enum, ForeignKey, Interval, Table
from sqlalchemy.orm import relationship
import enum

from app.models.base import Base, BaseModel


# Association table for session speakers
session_speakers = Table(
    "session_speakers",
    Base.metadata,
    Column("session_id", ForeignKey("sessions.id"), primary_key=True),
    Column("participant_id", ForeignKey("participants.id"), primary_key=True)
)


class SessionType(str, enum.Enum):
    """Session type enum."""
    KEYNOTE = "keynote"
    TALK = "talk"
    WORKSHOP = "workshop"
    PANEL = "panel"
    BREAK = "break"
    NETWORKING = "networking"


class SessionStatus(str, enum.Enum):
    """Session status enum."""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Session(BaseModel):
    """Session model."""
    __tablename__ = "sessions"

    event_id = Column(ForeignKey("events.id"), nullable=False)
    venue_id = Column(ForeignKey("venues.id"))
    title = Column(String(255), nullable=False)
    description = Column(Text)
    session_type = Column(Enum(SessionType), default=SessionType.TALK, nullable=False)
    status = Column(Enum(SessionStatus), default=SessionStatus.SCHEDULED)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    duration = Column(Interval)

    # Relationships
    event = relationship("Event", back_populates="sessions")
    venue = relationship("Venue", back_populates="sessions")
    speakers = relationship("Participant", secondary=session_speakers, back_populates="sessions")
