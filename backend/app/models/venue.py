"""Venue model."""
from sqlalchemy import Column, String, Integer, Text, JSON
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Venue(BaseModel):
    """Venue model."""
    __tablename__ = "venues"

    name = Column(String(255), nullable=False)
    description = Column(Text)
    capacity = Column(Integer)
    location = Column(String(255))
    equipment = Column(JSON)  # List of available equipment
    features = Column(JSON)  # Accessibility, AV capabilities, etc.

    # Relationships
    sessions = relationship("Session", back_populates="venue")
