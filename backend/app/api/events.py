"""Events API endpoints."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.event import Event, EventStatus
from app.schemas.event import EventCreate, EventUpdate, EventResponse, EventDashboard

router = APIRouter()


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(event: EventCreate, db: AsyncSession = Depends(get_db)):
    """Create a new event."""
    db_event = Event(
        name=event.name,
        description=event.description,
        start_date=event.start_date,
        end_date=event.end_date,
        location=event.location,
        status=EventStatus.DRAFT,
    )
    db.add(db_event)
    await db.commit()
    await db.refresh(db_event)
    return db_event


@router.get("/", response_model=List[EventResponse])
async def list_events(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """List all events with pagination."""
    result = await db.execute(select(Event).offset(skip).limit(limit))
    events = result.scalars().all()
    return events


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get event details by ID."""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Get counts
    participant_count = await db.scalar(
        select(func.count()).where(Event.participants.any(event_id=event_id))
    ) or 0
    session_count = await db.scalar(
        select(func.count()).where(Event.sessions.any(event_id=event_id))
    ) or 0
    
    response = EventResponse.model_validate(event)
    response.participant_count = participant_count
    response.session_count = session_count
    
    return response


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(event_id: UUID, event_update: EventUpdate, db: AsyncSession = Depends(get_db)):
    """Update an existing event."""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    update_data = event_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    await db.commit()
    await db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(event_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete an event."""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    await db.delete(event)
    await db.commit()
    return None


@router.get("/{event_id}/dashboard", response_model=EventDashboard)
async def get_event_dashboard(event_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get dashboard summary for an event."""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Get stats
    participant_count = len(event.participants) if event.participants else 0
    session_count = len(event.sessions) if event.sessions else 0
    pending_approvals = len([a for a in (event.approvals or []) if a.status.value == "pending"])
    
    return EventDashboard(
        event_id=event.id,
        event_name=event.name,
        status=event.status.value,
        agent_statuses={"scheduler": "idle", "email": "idle", "social": "idle"},
        recent_logs=[],
        pending_approvals_count=pending_approvals,
        participant_stats={"total": participant_count},
        session_count=session_count,
    )
