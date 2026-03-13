"""Participants API endpoints."""
import csv
import io
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.event import Event
from app.models.participant import Participant, ParticipantRole, ParticipantType
from app.schemas.participant import (
    ParticipantCreate,
    ParticipantUpdate,
    ParticipantResponse,
    ParticipantUploadResponse,
)

router = APIRouter()


@router.post("/{event_id}/participants", response_model=ParticipantResponse, status_code=status.HTTP_201_CREATED)
async def create_participant(
    event_id: UUID,
    participant: ParticipantCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a participant to an event."""
    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db_participant = Participant(
        event_id=event_id,
        name=participant.name,
        email=participant.email,
        role=ParticipantRole(participant.role),
        participant_type=ParticipantType(participant.participant_type),
        preferences=participant.preferences,
        availability=participant.availability,
    )
    db.add(db_participant)
    await db.commit()
    await db.refresh(db_participant)
    return db_participant


@router.get("/{event_id}/participants", response_model=List[ParticipantResponse])
async def list_participants(
    event_id: UUID,
    skip: int = 0,
    limit: int = 100,
    role: str = None,
    db: AsyncSession = Depends(get_db)
):
    """List participants for an event with optional role filter."""
    query = select(Participant).where(Participant.event_id == event_id)
    
    if role:
        query = query.where(Participant.role == role)
    
    result = await db.execute(query.offset(skip).limit(limit))
    participants = result.scalars().all()
    return participants


@router.post("/{event_id}/participants/upload", response_model=ParticipantUploadResponse)
async def upload_participants_csv(
    event_id: UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """Upload participants via CSV file."""
    # Verify event exists
    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")
    
    # Read CSV content
    content = await file.read()
    csv_text = content.decode('utf-8')
    
    # Parse CSV
    csv_reader = csv.DictReader(io.StringIO(csv_text))
    
    valid_rows = 0
    errors = []
    inserted = 0
    
    for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 (header is 1)
        try:
            # Required fields
            name = row.get('Name', '').strip()
            email = row.get('Email', '').strip()
            
            if not name or not email:
                errors.append({"row": row_num, "error": "Name and Email are required"})
                continue
            
            # Sanitize to prevent CSV injection
            name = name.lstrip('=+@-')
            email = email.lstrip('=+@-')
            
            # Validate email format
            try:
                EmailStr._validate(email)
            except Exception:
                errors.append({"row": row_num, "error": f"Invalid email: {email}"})
                continue
            
            # Check for duplicates in DB
            existing = await db.execute(
                select(Participant).where(
                    Participant.event_id == event_id,
                    Participant.email == email
                )
            )
            if existing.scalar_one_or_none():
                errors.append({"row": row_num, "error": f"Email already exists: {email}"})
                continue
            
            # Get optional fields
            role_str = row.get('Role', 'attendee').strip().lower()
            role = ParticipantRole(role_str) if role_str in [r.value for r in ParticipantRole] else ParticipantRole.ATTENDEE
            
            participant_type_str = row.get('Type', 'in_person').strip().lower()
            participant_type = ParticipantType(participant_type_str) if participant_type_str in [t.value for t in ParticipantType] else ParticipantType.IN_PERSON
            
            # Create participant
            db_participant = Participant(
                event_id=event_id,
                name=name,
                email=email,
                role=role,
                participant_type=participant_type,
            )
            db.add(db_participant)
            valid_rows += 1
            
        except Exception as e:
            errors.append({"row": row_num, "error": str(e)})
    
    if valid_rows > 0:
        await db.commit()
        inserted = valid_rows
    
    total_rows = valid_rows + len(errors)
    
    return ParticipantUploadResponse(
        total_rows=total_rows,
        valid_rows=valid_rows,
        inserted=inserted,
        errors=errors,
        message=f"Processed {total_rows} rows: {inserted} inserted, {len(errors)} errors"
    )


@router.get("/{event_id}/participants/{participant_id}", response_model=ParticipantResponse)
async def get_participant(
    event_id: UUID,
    participant_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get participant details."""
    result = await db.execute(
        select(Participant)
        .where(Participant.id == participant_id, Participant.event_id == event_id)
    )
    participant = result.scalar_one_or_none()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    return participant


@router.put("/{event_id}/participants/{participant_id}", response_model=ParticipantResponse)
async def update_participant(
    event_id: UUID,
    participant_id: UUID,
    participant_update: ParticipantUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a participant."""
    result = await db.execute(
        select(Participant)
        .where(Participant.id == participant_id, Participant.event_id == event_id)
    )
    participant = result.scalar_one_or_none()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    update_data = participant_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(participant, field, value)
    
    await db.commit()
    await db.refresh(participant)
    return participant


@router.delete("/{event_id}/participants/{participant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_participant(
    event_id: UUID,
    participant_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Remove a participant."""
    result = await db.execute(
        select(Participant)
        .where(Participant.id == participant_id, Participant.event_id == event_id)
    )
    participant = result.scalar_one_or_none()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    await db.delete(participant)
    await db.commit()
    return None
