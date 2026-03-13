"""Seed data for TechSummit 2026 demo."""
import asyncio
import uuid
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.event import Event, EventStatus
from app.models.participant import Participant, ParticipantRole, ParticipantType
from app.models.session import Session, SessionType, SessionStatus
from app.models.venue import Venue


async def create_demo_data():
    """Create TechSummit 2026 demo data."""
    async with AsyncSessionLocal() as db:
        # Create event
        event = Event(
            name="TechSummit 2026",
            description="Annual technology conference featuring AI, blockchain, and cloud computing innovations",
            start_date=datetime(2026, 6, 15, 9, 0),
            end_date=datetime(2026, 6, 15, 18, 0),
            location="San Francisco Convention Center",
            status=EventStatus.ACTIVE
        )
        db.add(event)
        await db.flush()
        
        # Create venues
        venues = [
            Venue(
                event_id=event.id,
                name="Main Hall",
                description="Large auditorium for keynote presentations",
                capacity=500,
                location="Level 1",
                equipment=["projector", "sound_system", "stage", "lighting"],
                features=["wheelchair_accessible", "live_streaming"]
            ),
            Venue(
                event_id=event.id,
                name="Workshop Room A",
                description="Interactive workshop space",
                capacity=50,
                location="Level 2",
                equipment=["whiteboard", "projector", "tables"],
                features=["wheelchair_accessible"]
            ),
            Venue(
                event_id=event.id,
                name="Conference Room B",
                description="Medium-sized conference room",
                capacity=100,
                location="Level 3",
                equipment=["projector", "sound_system", "video_conference"],
                features=["wheelchair_accessible", "recording"]
            ),
            Venue(
                event_id=event.id,
                name="Networking Lounge",
                description="Casual networking space",
                capacity=200,
                location="Level 4",
                equipment=["catering_area", "standing_tables"],
                features=["bar_service", "relaxed_seating"]
            )
        ]
        
        for venue in venues:
            db.add(venue)
        await db.flush()
        
        # Create participants
        participants = [
            # Speakers
            Participant(
                event_id=event.id,
                name="Dr. Sarah Chen",
                email="sarah.chen@techcorp.com",
                role=ParticipantRole.SPEAKER,
                participant_type=ParticipantType.IN_PERSON,
                preferences={"dietary": "vegetarian", "av_equipment": True},
                availability={"all_days": True}
            ),
            Participant(
                event_id=event.id,
                name="Prof. Michael Rodriguez",
                email="m.rodriguez@university.edu",
                role=ParticipantRole.SPEAKER,
                participant_type=ParticipantType.IN_PERSON,
                preferences={"travel_assistance": True},
                availability={"all_days": True}
            ),
            Participant(
                event_id=event.id,
                name="Lisa Thompson",
                email="lisa.t@startup.io",
                role=ParticipantRole.SPEAKER,
                participant_type=ParticipantType.HYBRID,
                preferences={"remote_setup": True},
                availability={"morning_only": True}
            ),
            # Volunteers
            Participant(
                event_id=event.id,
                name="James Wilson",
                email="jwilson@volunteer.org",
                role=ParticipantRole.VOLUNTEER,
                participant_type=ParticipantType.IN_PERSON,
                preferences={"shift": "morning", "role": "registration"},
                availability={"jun_15": True}
            ),
            Participant(
                event_id=event.id,
                name="Emily Davis",
                email="emily.d@volunteer.org",
                role=ParticipantRole.VOLUNTEER,
                participant_type=ParticipantType.IN_PERSON,
                preferences={"shift": "afternoon", "role": "session_support"},
                availability={"jun_15": True}
            ),
            # Attendee
            Participant(
                event_id=event.id,
                name="Alex Johnson",
                email="alex.j@techfan.com",
                role=ParticipantRole.ATTENDEE,
                participant_type=ParticipantType.IN_PERSON,
                preferences={"sessions": ["AI", "blockchain"]},
                availability={"jun_15": True}
            )
        ]
        
        for participant in participants:
            db.add(participant)
        await db.flush()
        
        # Create sessions
        sessions = [
            # Keynote
            Session(
                event_id=event.id,
                title="The Future of AI in Enterprise",
                description="Exploring how AI is transforming business operations and strategy",
                session_type=SessionType.KEYNOTE,
                track="AI/ML",
                duration_minutes=90,
                expected_attendance=450,
                venue_id=venues[0].id,  # Main Hall
                status=SessionStatus.PENDING
            ),
            # Workshops
            Session(
                event_id=event.id,
                title="Hands-on Blockchain Development",
                description="Build your first smart contract in this interactive workshop",
                session_type=SessionType.WORKSHOP,
                track="Blockchain",
                duration_minutes=120,
                expected_attendance=45,
                venue_id=venues[1].id,  # Workshop Room A
                status=SessionStatus.PENDING
            ),
            Session(
                event_id=event.id,
                title="Cloud Architecture Best Practices",
                description="Learn scalable cloud design patterns from industry experts",
                session_type=SessionType.TALK,
                track="Cloud",
                duration_minutes=60,
                expected_attendance=90,
                venue_id=venues[2].id,  # Conference Room B
                status=SessionStatus.PENDING
            ),
            # Panels
            Session(
                event_id=event.id,
                title="Women in Tech Leadership Panel",
                description="Discussion on diversity and inclusion in technology leadership",
                session_type=SessionType.PANEL,
                track="Leadership",
                duration_minutes=75,
                expected_attendance=150,
                venue_id=venues[2].id,  # Conference Room B
                status=SessionStatus.PENDING
            ),
            # Networking
            Session(
                event_id=event.id,
                title="Lunch & Networking",
                description="Informal networking session during lunch break",
                session_type=SessionType.NETWORKING,
                track="Community",
                duration_minutes=90,
                expected_attendance=200,
                venue_id=venues[3].id,  # Networking Lounge
                status=SessionStatus.PENDING
            )
        ]
        
        for session in sessions:
            db.add(session)
        
        await db.commit()
        
        print(f"✅ Created TechSummit 2026 demo data:")
        print(f"   Event: {event.name}")
        print(f"   Venues: {len(venues)}")
        print(f"   Participants: {len(participants)}")
        print(f"   Sessions: {len(sessions)}")
        
        return event.id


if __name__ == "__main__":
    asyncio.run(create_demo_data())
