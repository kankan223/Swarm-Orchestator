#!/usr/bin/env python3
"""
TechSummit 2026 Demo Data Seeder
Creates realistic demo data for the ELS system with intentional conflicts
"""

import asyncio
import json
from datetime import datetime, timedelta
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Event, Participant, Session, Room, ConflictLog
from app.db.database import get_async_session


# Demo data constants
EVENT_ID = "techsummit-2026"
EVENT_NAME = "TechSummit 2026"
EVENT_START = datetime(2026, 6, 15, 9, 0)
EVENT_END = datetime(2026, 6, 15, 18, 0)
EVENT_VENUE = "Silicon Valley Convention Center"


# Realistic participant data
PARTICIPANTS = [
    # Speakers (10)
    {"name": "Dr. Sarah Chen", "email": "sarah.chen@techcorp.io", "role": "speaker"},
    {"name": "Prof. Marcus Rodriguez", "email": "m.rodriguez@university.edu", "role": "speaker"},
    {"name": "Jennifer Kim", "email": "jen.kim@startupfoundry.co", "role": "speaker"},
    {"name": "Alex Thompson", "email": "alex.thompson@ainnovation.lab", "role": "speaker"},
    {"name": "Dr. Elena Volkov", "email": "e.volkov@quantum.systems", "role": "speaker"},
    {"name": "Raj Patel", "email": "raj.patel@blockchain.tech", "role": "speaker"},
    {"name": "Dr. Lisa Wang", "email": "lisa.wang@biotech.research", "role": "speaker"},
    {"name": "Michael O'Brien", "email": "michael@cybersecurity.global", "role": "speaker"},
    {"name": "Dr. Ahmed Hassan", "email": "ahmed@cloud.infra", "role": "speaker"},
    {"name": "Sophie Laurent", "email": "sophie.laurent@ai.paris", "role": "speaker"},
    
    # VIPs (5)
    {"name": "David Chen", "email": "david.chen@vc.firm", "role": "vip"},
    {"name": "Maria Garcia", "email": "maria.g@enterprise.tech", "role": "vip"},
    {"name": "James Wilson", "email": "j.wilson@investment.group", "role": "vip"},
    {"name": "Nina Petrov", "email": "nina.p@tech.fund", "role": "vip"},
    {"name": "Robert Chang", "email": "robert.chang@accelerator.io", "role": "vip"},
    
    # Students (15)
    {"name": "Emma Johnson", "email": "emma.j@university.edu", "role": "student"},
    {"name": "Lucas Smith", "email": "lucas.s@college.edu", "role": "student"},
    {"name": "Olivia Brown", "email": "olivia.b@tech.school", "role": "student"},
    {"name": "Noah Davis", "email": "noah.d@cs.university", "role": "student"},
    {"name": "Ava Miller", "email": "ava.miller@engineering.edu", "role": "student"},
    {"name": "Liam Wilson", "email": "liam.w@stem.college", "role": "student"},
    {"name": "Isabella Moore", "email": "isabella.m@tech.university", "role": "student"},
    {"name": "Mason Taylor", "email": "mason.t@cs.school", "role": "student"},
    {"name": "Mia Anderson", "email": "mia.a@engineering.college", "role": "student"},
    {"name": "Ethan Thomas", "email": "ethan.t@tech.edu", "role": "student"},
    {"name": "Charlotte Jackson", "email": "charlotte.j@stem.university", "role": "student"},
    {"name": "Aiden White", "email": "aiden.w@cs.college", "role": "student"},
    {"name": "Amelia Harris", "email": "amelia.h@tech.school", "role": "student"},
    {"name": "Oliver Martin", "email": "oliver.m@engineering.edu", "role": "student"},
    {"name": "Sophia Thompson", "email": "sophia.t@cs.university", "role": "student"},
    
    # Press (5)
    {"name": "John Smith", "email": "john.smith@techjournal.com", "role": "press"},
    {"name": "Sarah Williams", "email": "sarah.w@news.tech", "role": "press"},
    {"name": "Michael Brown", "email": "michael.b@innovation.report", "role": "press"},
    {"name": "Emily Davis", "email": "emily.d@techmagazine.io", "role": "press"},
    {"name": "Daniel Miller", "email": "daniel.m@startup.news", "role": "press"},
    
    # Volunteers (10)
    {"name": "Kevin Lee", "email": "kevin.lee@volunteer.tech", "role": "volunteer"},
    {"name": "Rachel Green", "email": "rachel.g@event.help", "role": "volunteer"},
    {"name": "Chris Martin", "email": "chris.m@volunteer.io", "role": "volunteer"},
    {"name": "Jessica Taylor", "email": "jessica.t@event.support", "role": "volunteer"},
    {"name": "Ryan Anderson", "email": "ryan.a@volunteer.tech", "role": "volunteer"},
    {"name": "Michelle White", "email": "michelle.w@event.help", "role": "volunteer"},
    {"name": "Jason Hall", "email": "jason.h@volunteer.io", "role": "volunteer"},
    {"name": "Ashley Clark", "email": "ashley.c@event.support", "role": "volunteer"},
    {"name": "Brian Lewis", "email": "brian.l@volunteer.tech", "role": "volunteer"},
    {"name": "Nicole Walker", "email": "nicole.w@event.help", "role": "volunteer"},
    
    # Regular Attendees (5)
    {"name": "Tom Johnson", "email": "tom.j@attendee.tech", "role": "attendee"},
    {"name": "Lisa Anderson", "email": "lisa.a@tech.enthusiast", "role": "attendee"},
    {"name": "Mark Wilson", "email": "mark.w@tech.lover", "role": "attendee"},
    {"name": "Julia Moore", "email": "julia.m@tech.fan", "role": "attendee"},
    {"name": "Steve Taylor", "email": "steve.t@tech.attendee", "role": "attendee"},
]

# Sessions with intentional conflicts
SESSIONS = [
    # Keynote (Main Hall, 9:00-10:00)
    {
        "title": "The Future of AI: Beyond Large Language Models",
        "speaker": "Dr. Sarah Chen",
        "duration_minutes": 60,
        "expected_attendance": 450,
        "session_type": "keynote",
        "track": "AI/ML"
    },
    
    # Morning Sessions (10:30-11:30)
    {
        "title": "Quantum Computing: Practical Applications Today",
        "speaker": "Dr. Elena Volkov",
        "duration_minutes": 60,
        "expected_attendance": 80,
        "session_type": "talk",
        "track": "Quantum"
    },
    {
        "title": "Building Scalable Microservices with Kubernetes",
        "speaker": "Jennifer Kim",
        "duration_minutes": 60,
        "expected_attendance": 120,
        "session_type": "workshop",
        "track": "DevOps"
    },
    {
        "title": "Cybersecurity in the Age of AI",
        "speaker": "Michael O'Brien",
        "duration_minutes": 60,
        "expected_attendance": 90,
        "session_type": "talk",
        "track": "Security"
    },
    
    # Late Morning Sessions (11:45-12:45) - CONFLICT: Same room, overlapping time
    {
        "title": "Blockchain Beyond Cryptocurrency",
        "speaker": "Raj Patel",
        "duration_minutes": 60,
        "expected_attendance": 70,
        "session_type": "talk",
        "track": "Blockchain"
    },
    {
        "title": "Cloud-Native Architecture Patterns",  # CONFLICT: Same room as above
        "speaker": "Dr. Ahmed Hassan",
        "duration_minutes": 60,
        "expected_attendance": 85,
        "session_type": "talk",
        "track": "Cloud"
    },
    
    # Afternoon Sessions (14:00-15:00)
    {
        "title": "Biotechnology and AI: A Revolutionary Partnership",
        "speaker": "Dr. Lisa Wang",
        "duration_minutes": 60,
        "expected_attendance": 95,
        "session_type": "talk",
        "track": "BioTech"
    },
    {
        "title": "Machine Learning in Production",
        "speaker": "Alex Thompson",
        "duration_minutes": 60,
        "expected_attendance": 110,
        "session_type": "workshop",
        "track": "AI/ML"
    },
    {
        "title": "The Future of Remote Work Technology",
        "speaker": "Sophie Laurent",
        "duration_minutes": 60,
        "expected_attendance": 75,
        "session_type": "panel",
        "track": "Future Tech"
    },
    
    # Late Afternoon (15:30-16:30)
    {
        "title": "Investing in Deep Tech",
        "speaker": "Prof. Marcus Rodriguez",
        "duration_minutes": 60,
        "expected_attendance": 65,
        "session_type": "talk",
        "track": "Investment"
    }
]

# Room configurations
ROOMS = [
    {
        "name": "Main Hall",
        "capacity": 500,
        "floor": 1,
        "equipment": ["projector", "sound_system", "stage", "lighting"]
    },
    {
        "name": "Workshop Room A",
        "capacity": 50,
        "floor": 2,
        "equipment": ["projector", "whiteboard", "tables"]
    },
    {
        "name": "Conference Room B",
        "capacity": 100,
        "floor": 2,
        "equipment": ["projector", "sound_system", "video_conference"]
    },
    {
        "name": "Networking Lounge",
        "capacity": 200,
        "floor": 1,
        "equipment": ["sound_system", "flexible_seating"]
    }
]


async def clear_existing_data(session: AsyncSession):
    """Clear existing demo data"""
    print("🧹 Clearing existing demo data...")
    
    # Delete in order of dependencies
    await session.execute(select(ConflictLog).where(ConflictLog.event_id == EVENT_ID))
    await session.execute(select(Session).where(Session.event_id == EVENT_ID))
    await session.execute(select(Participant).where(Participant.event_id == EVENT_ID))
    await session.execute(select(Room).where(Room.event_id == EVENT_ID))
    await session.execute(select(Event).where(Event.id == EVENT_ID))
    
    await session.commit()
    print("✅ Existing data cleared")


async def create_event(session: AsyncSession) -> Event:
    """Create the main event"""
    print(f"📅 Creating event: {EVENT_NAME}")
    
    event = Event(
        id=EVENT_ID,
        name=EVENT_NAME,
        description="Join us for TechSummit 2026, the premier technology conference bringing together innovators, entrepreneurs, and thought leaders from around the world. Experience cutting-edge talks, hands-on workshops, and unparalleled networking opportunities.",
        start_date=EVENT_START,
        end_date=EVENT_END,
        venue=EVENT_VENUE,
        status="active"
    )
    
    session.add(event)
    await session.commit()
    await session.refresh(event)
    
    print(f"✅ Event created: {event.name}")
    return event


async def create_rooms(session: AsyncSession, event: Event) -> list[Room]:
    """Create venue rooms"""
    print("🏢 Creating rooms...")
    
    rooms = []
    for room_data in ROOMS:
        room = Room(
            id=str(uuid4()),
            event_id=event.id,
            name=room_data["name"],
            capacity=room_data["capacity"],
            floor=room_data["floor"],
            equipment=room_data["equipment"]
        )
        session.add(room)
        rooms.append(room)
    
    await session.commit()
    print(f"✅ Created {len(rooms)} rooms")
    return rooms


async def create_participants(session: AsyncSession, event: Event) -> list[Participant]:
    """Create participants"""
    print("👥 Creating participants...")
    
    participants = []
    for i, participant_data in enumerate(PARTICIPANTS):
        participant = Participant(
            id=str(uuid4()),
            event_id=event.id,
            name=participant_data["name"],
            email=participant_data["email"],
            role=participant_data["role"],
            confirmed=True
        )
        session.add(participant)
        participants.append(participant)
    
    await session.commit()
    print(f"✅ Created {len(participants)} participants")
    
    # Print role distribution
    role_counts = {}
    for p in participants:
        role_counts[p.role] = role_counts.get(p.role, 0) + 1
    
    print("📊 Role distribution:")
    for role, count in role_counts.items():
        print(f"   {role}: {count}")
    
    return participants


async def create_sessions_with_conflicts(session: AsyncSession, event: Event, rooms: list[Room]) -> list[Session]:
    """Create sessions with intentional conflicts"""
    print("🎯 Creating sessions with conflicts...")
    
    # Map rooms to sessions
    room_map = {
        "Main Hall": rooms[0],      # Capacity 500
        "Workshop Room A": rooms[1], # Capacity 50
        "Conference Room B": rooms[2], # Capacity 100
        "Networking Lounge": rooms[3]  # Capacity 200
    }
    
    # Create sessions with specific room assignments and times
    session_assignments = [
        # Session 0: Keynote in Main Hall
        {"session_idx": 0, "room": "Main Hall", "start": EVENT_START.replace(hour=9, minute=0)},
        
        # Session 1: Quantum in Workshop Room A
        {"session_idx": 1, "room": "Workshop Room A", "start": EVENT_START.replace(hour=10, minute=30)},
        
        # Session 2: Microservices in Conference Room B
        {"session_idx": 2, "room": "Conference Room B", "start": EVENT_START.replace(hour=10, minute=30)},
        
        # Session 3: Cybersecurity in Networking Lounge
        {"session_idx": 3, "room": "Networking Lounge", "start": EVENT_START.replace(hour=10, minute=30)},
        
        # CONFLICT: Sessions 4 and 5 in Conference Room B with overlapping times
        {"session_idx": 4, "room": "Conference Room B", "start": EVENT_START.replace(hour=11, minute=45)},
        {"session_idx": 5, "room": "Conference Room B", "start": EVENT_START.replace(hour=12, minute=0)}, # Overlaps!
        
        # Session 6: BioTech in Workshop Room A
        {"session_idx": 6, "room": "Workshop Room A", "start": EVENT_START.replace(hour=14, minute=0)},
        
        # Session 7: ML in Production in Conference Room B
        {"session_idx": 7, "room": "Conference Room B", "start": EVENT_START.replace(hour=14, minute=0)},
        
        # Session 8: Remote Work in Networking Lounge
        {"session_idx": 8, "room": "Networking Lounge", "start": EVENT_START.replace(hour=14, minute=0)},
        
        # Session 9: Investment in Workshop Room A
        {"session_idx": 9, "room": "Workshop Room A", "start": EVENT_START.replace(hour=15, minute=30)},
    ]
    
    sessions = []
    for assignment in session_assignments:
        session_data = SESSIONS[assignment["session_idx"]]
        room = room_map[assignment["room"]]
        start_time = assignment["start"]
        end_time = start_time + timedelta(minutes=session_data["duration_minutes"])
        
        session = Session(
            id=str(uuid4()),
            event_id=event.id,
            title=session_data["title"],
            speaker_id=session_data["speaker"],  # Store speaker name for now
            duration_minutes=session_data["duration_minutes"],
            expected_attendance=session_data["expected_attendance"],
            track=session_data["track"],
            session_type=session_data["session_type"],
            # Schedule info (will be moved to Schedule table later)
            scheduled_start=start_time,
            scheduled_end=end_time,
            assigned_room=room.name
        )
        
        session.add(session)
        sessions.append(session)
    
    await session.commit()
    print(f"✅ Created {len(sessions)} sessions")
    
    # Highlight the conflicts
    print("⚠️  INTENTIONAL CONFLICTS CREATED:")
    print("   • Room double-booking: Conference Room B has overlapping sessions")
    print("   • Sessions 4 & 5 overlap: 11:45-12:45 and 12:00-13:00")
    
    return sessions


async def create_conflict_logs(session: AsyncSession, event: Event):
    """Create explicit conflict logs for demo purposes"""
    print("📝 Creating conflict logs...")
    
    conflicts = [
        {
            "conflict_type": "room_double_booking",
            "description": "Conference Room B is double-booked with overlapping sessions",
            "resolution": "Pending scheduler agent resolution",
            "resolved": False
        },
        {
            "conflict_type": "speaker_availability",
            "description": "Dr. Ahmed Hassan's session overlaps with previous booking",
            "resolution": "Need to reschedule to available slot",
            "resolved": False
        }
    ]
    
    for conflict_data in conflicts:
        conflict = ConflictLog(
            id=str(uuid4()),
            event_id=event.id,
            conflict_type=conflict_data["conflict_type"],
            description=conflict_data["description"],
            resolution=conflict_data["resolution"],
            resolved=conflict_data["resolved"],
            created_at=datetime.utcnow()
        )
        session.add(conflict)
    
    await session.commit()
    print(f"✅ Created {len(conflicts)} conflict logs")


async def main():
    """Main seeder function"""
    print("🚀 Starting TechSummit 2026 demo data seeding...")
    print("=" * 60)
    
    async with get_async_session() as session:
        try:
            # Clear existing data
            await clear_existing_data(session)
            
            # Create event
            event = await create_event(session)
            
            # Create rooms
            rooms = await create_rooms(session, event)
            
            # Create participants
            participants = await create_participants(session, event)
            
            # Create sessions with conflicts
            sessions = await create_sessions_with_conflicts(session, event, rooms)
            
            # Create conflict logs
            await create_conflict_logs(session, event)
            
            print("=" * 60)
            print("🎉 TechSummit 2026 demo data created successfully!")
            print(f"📊 Summary:")
            print(f"   • Event: {event.name}")
            print(f"   • Participants: {len(participants)}")
            print(f"   • Sessions: {len(sessions)}")
            print(f"   • Rooms: {len(rooms)}")
            print(f"   • Conflicts: 2 (intentional for demo)")
            print("=" * 60)
            print("🔥 Ready for swarm agent demo!")
            
        except Exception as e:
            print(f"❌ Error seeding data: {e}")
            await session.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(main())
