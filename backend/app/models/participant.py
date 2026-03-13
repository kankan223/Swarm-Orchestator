"""Participant model."""
from sqlalchemy import Column, String, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class ParticipantRole(str, enum.Enum):
    """Participant role enum."""
    ATTENDEE = "attendee"
    SPEAKER = "speaker"
    VOLUNTEER = "volunteer"
    ORGANIZER = "organizer"
    SPONSOR = "sponsor"


class ParticipantType(str, enum.Enum):
    """Participant type enum."""
    IN_PERSON = "in_person"
    VIRTUAL = "virtual"
    HYBRID = "hybrid"


class Participant(BaseModel):
    """Participant model."""
    __tablename__ = "participants"

    event_id = Column(ForeignKey("events.id"), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    role = Column(Enum(ParticipantRole), default=ParticipantRole.ATTENDEE, nullable=False)
    participant_type = Column(Enum(ParticipantType), default=ParticipantType.IN_PERSON)
    preferences = Column(JSON)  # Store preferences as JSON
    availability = Column(JSON)  # Store availability windows

    # Relationships
    event = relationship("Event", back_populates="participants")
    sessions = relationship("Session", secondary="session_speakers", back_populates="speakers")
