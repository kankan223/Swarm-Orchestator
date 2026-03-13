"""
ELS Database Models - String-based event_id support to avoid 422 errors.
Uses SQLAlchemy with proper event_id handling for hackathon deployment.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, String, DateTime, Text, JSON, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from uuid import UUID as PythonUUID
import json

Base = declarative_base()

class Event(Base):
    """Event model with string-based event_id support."""
    __tablename__ = "events"
    
    # Primary UUID key for database
    id = Column(PostgreSQLUUID(as_uuid=True), primary_key=True, default=PythonUUID)
    
    # Human-readable event_id for API compatibility
    event_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Event details
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Status tracking
    status = Column(String(50), default="draft")
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Configuration storage (JSON field for flexibility)
    config = Column(JSON, default=dict)
    
    def __repr__(self):
        return f"<Event(id={self.id}, event_id='{self.event_id}', name='{self.name}')>"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary with string event_id."""
        return {
            "id": str(self.id),  # Convert UUID to string for API
            "event_id": self.event_id,  # Human-readable ID
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "config": self.config or {},
        }

class Session(Base):
    """Session model with string event_id reference."""
    __tablename__ = "sessions"
    
    id = Column(PostgreSQLUUID(as_uuid=True), primary_key=True, default=PythonUUID)
    event_id = Column(String(100), nullable=False, index=True)  # String reference
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    location = Column(String(255), nullable=True)
    speaker = Column(String(255), nullable=True)
    max_attendees = Column(Integer, default=0)
    current_attendees = Column(Integer, default=0)
    status = Column(String(50), default="scheduled")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    event = relationship("Event", backref="sessions")
    
    def __repr__(self):
        return f"<Session(id={self.id}, event_id='{self.event_id}', title='{self.title}')>"

class Participant(Base):
    """Participant model with string event_id reference."""
    __tablename__ = "participants"
    
    id = Column(PostgreSQLUUID(as_uuid=True), primary_key=True, default=PythonUUID)
    event_id = Column(String(100), nullable=False, index=True)  # String reference
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    phone = Column(String(50), nullable=True)
    role = Column(String(100), default="attendee")
    status = Column(String(50), default="registered")
    dietary_requirements = Column(Text, nullable=True)
    special_needs = Column(Text, nullable=True)
    checked_in = Column(Boolean, default=False)
    checked_in_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Participant(id={self.id}, email='{self.email}', event_id='{self.event_id}')>"

class Venue(Base):
    """Venue model with string event_id reference."""
    __tablename__ = "venues"
    
    id = Column(PostgreSQLUUID(as_uuid=True), primary_key=True, default=PythonUUID)
    event_id = Column(String(100), nullable=False, index=True)  # String reference
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=False)
    capacity = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    facilities = Column(JSON, default=list)
    contact_info = Column(JSON, default=dict)
    status = Column(String(50), default="available")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Venue(id={self.id}, name='{self.name}', event_id='{self.event_id}')>"

# Database utility functions
class DatabaseManager:
    """Database manager with string event_id support."""
    
    @staticmethod
    def get_event_by_string_id(session, event_id: str) -> Optional[Event]:
        """Get event by human-readable string ID."""
        return session.query(Event).filter(Event.event_id == event_id).first()
    
    @staticmethod
    def get_event_by_uuid(session, event_uuid: PythonUUID) -> Optional[Event]:
        """Get event by database UUID."""
        return session.query(Event).filter(Event.id == event_uuid).first()
    
    @staticmethod
    def create_event_with_string_id(session, event_data: Dict[str, Any]) -> Event:
        """Create event with both UUID and string ID."""
        import uuid
        
        event = Event(
            id=event_data.get("id", uuid.uuid4()),
            event_id=event_data["event_id"],  # Human-readable ID
            name=event_data["name"],
            description=event_data.get("description"),
            config=event_data.get("config", {})
        )
        
        session.add(event)
        session.commit()
        return event
    
    @staticmethod
    def get_sessions_by_event_id(session, event_id: str) -> List[Session]:
        """Get sessions by string event_id."""
        return session.query(Session).filter(Session.event_id == event_id).all()
    
    @staticmethod
    def get_participants_by_event_id(session, event_id: str) -> List[Participant]:
        """Get participants by string event_id."""
        return session.query(Participant).filter(Participant.event_id == event_id).all()

# Health check endpoint support
class HealthChecker:
    """Database health checker for monitoring."""
    
    @staticmethod
    def check_database_health(session) -> Dict[str, Any]:
        """Check database connectivity and basic operations."""
        try:
            # Test basic query
            event_count = session.query(Event).count()
            
            # Test string ID lookup
            test_event = session.query(Event).filter(Event.event_id == "health-check").first()
            
            return {
                "status": "healthy",
                "database": "connected",
                "event_count": event_count,
                "string_id_support": True,
                "test_query": "passed"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "database": "error",
                "error": str(e),
                "test_query": "failed"
            }

# Migration support
def create_string_id_migration():
    """SQL to add string event_id column to existing events table."""
    return """
    -- Add string event_id column if it doesn't exist
    DO $$
    BEGIN;
    
    -- Add event_id column if not exists
    ALTER TABLE events 
    ADD COLUMN IF NOT EXISTS event_id VARCHAR(100) UNIQUE;
    
    -- Create index for performance
    CREATE INDEX IF NOT EXISTS idx_events_event_id ON events(event_id);
    
    -- Update existing events with generated string IDs
    UPDATE events 
    SET event_id = 'event-' || LEFT(id::text, 8)
    WHERE event_id IS NULL;
    
    COMMIT;
    $$;
    """
