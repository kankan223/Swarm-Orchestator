"""Agent log model."""
from sqlalchemy import Column, String, Text, Enum, ForeignKey, JSON, Integer
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class LogLevel(str, enum.Enum):
    """Log level enum."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class AgentLog(BaseModel):
    """Agent activity log model."""
    __tablename__ = "agent_logs"

    event_id = Column(ForeignKey("events.id"), nullable=False)
    agent_name = Column(String(50), nullable=False)  # scheduler, email_agent, etc.
    action = Column(String(100), nullable=False)  # what the agent did
    level = Column(Enum(LogLevel), default=LogLevel.INFO)
    message = Column(Text)
    meta_data = Column(JSON)  # Renamed from metadata (reserved)
    duration_ms = Column(Integer)  # How long the action took

    # Relationships
    event = relationship("Event", back_populates="agent_logs")
