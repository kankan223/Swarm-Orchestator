"""Sessions API endpoints."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.session import Session, SessionStatus
from app.models.event import Event
from app.schemas.session import SessionCreate, SessionUpdate, SessionResponse

router = APIRouter()


@router.post("/{event_id}/sessions", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    event_id: UUID,
    session: SessionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new session for an event."""
    # Verify event exists
    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db_session = Session(
        event_id=event_id,
        title=session.title,
        description=session.description,
        session_type=session.session_type,
        track=session.track,
        duration_minutes=session.duration_minutes,
        expected_attendance=session.expected_attendance,
        venue_id=session.venue_id,
        status=SessionStatus.PENDING,
    )
    db.add(db_session)
    await db.commit()
    await db.refresh(db_session)
    return db_session


@router.get("/{event_id}/sessions", response_model=List[SessionResponse])
async def list_sessions(
    event_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """List all sessions for an event."""
    result = await db.execute(
        select(Session)
        .where(Session.event_id == event_id)
        .offset(skip)
        .limit(limit)
    )
    sessions = result.scalars().all()
    return sessions


@router.get("/{event_id}/sessions/{session_id}", response_model=SessionResponse)
async def get_session(
    event_id: UUID,
    session_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get session details."""
    result = await db.execute(
        select(Session)
        .where(Session.id == session_id, Session.event_id == event_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session


@router.put("/{event_id}/sessions/{session_id}", response_model=SessionResponse)
async def update_session(
    event_id: UUID,
    session_id: UUID,
    session_update: SessionUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a session."""
    result = await db.execute(
        select(Session)
        .where(Session.id == session_id, Session.event_id == event_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    update_data = session_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(session, field, value)
    
    await db.commit()
    await db.refresh(session)
    return session


@router.delete("/{event_id}/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    event_id: UUID,
    session_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a session."""
    result = await db.execute(
        select(Session)
        .where(Session.id == session_id, Session.event_id == event_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    await db.delete(session)
    await db.commit()
    return None
