"""Conflict model."""
from sqlalchemy import Column, String, Text, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class ConflictSeverity(str, enum.Enum):
    """Conflict severity enum."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ConflictStatus(str, enum.Enum):
    """Conflict resolution status."""
    DETECTED = "detected"
    PENDING = "pending"
    RESOLVED = "resolved"
    IGNORED = "ignored"


class ConflictType(str, enum.Enum):
    """Type of conflict."""
    TIME = "time"  # Overlapping sessions
    VENUE = "venue"  # Venue double-booked
    SPEAKER = "speaker"  # Speaker conflict
    AVAILABILITY = "availability"  # Participant not available


class Conflict(BaseModel):
    """Scheduling conflict model."""
    __tablename__ = "conflicts"

    event_id = Column(ForeignKey("events.id"), nullable=False)
    session_id_1 = Column(ForeignKey("sessions.id"))
    session_id_2 = Column(ForeignKey("sessions.id"))
    participant_id = Column(ForeignKey("participants.id"))
    conflict_type = Column(Enum(ConflictType), nullable=False)
    severity = Column(Enum(ConflictSeverity), nullable=False)
    status = Column(Enum(ConflictStatus), default=ConflictStatus.DETECTED)
    description = Column(Text)
    suggested_resolution = Column(Text)
    resolution = Column(Text)
    meta_data = Column(JSON)  # Renamed from metadata (reserved)

    # Relationships
    event = relationship("Event", back_populates="conflicts")
