"""Logs API endpoints."""
from typing import List
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc

from app.db.session import get_db
from app.models.agent_log import AgentLog
from app.models.event import Event
from app.schemas.agent_log import AgentLogResponse

router = APIRouter()


@router.get("/{event_id}", response_model=List[AgentLogResponse])
async def get_logs(
    event_id: UUID,
    agent_name: str = None,
    level: str = None,
    since: datetime = None,
    skip: int = 0,
    limit: int = Query(default=50, le=500),
    db: AsyncSession = Depends(get_db)
):
    """Get paginated agent logs for an event.
    
    - **event_id**: Event UUID
    - **agent_name**: Filter by agent (scheduler, email_agent, etc.)
    - **level**: Filter by log level (debug, info, warning, error, success)
    - **since**: Only return logs after this timestamp
    - **skip**: Number of records to skip (pagination)
    - **limit**: Max records to return (default 50, max 500)
    """
    # Verify event exists
    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Build query
    query = select(AgentLog).where(AgentLog.event_id == event_id)
    
    if agent_name:
        query = query.where(AgentLog.agent_name == agent_name)
    
    if level:
        query = query.where(AgentLog.level == level)
    
    if since:
        query = query.where(AgentLog.created_at >= since)
    
    # Order by newest first
    query = query.order_by(desc(AgentLog.created_at))
    
    # Apply pagination
    result = await db.execute(query.offset(skip).limit(limit))
    logs = result.scalars().all()
    
    return logs


@router.get("/{event_id}/latest", response_model=AgentLogResponse)
async def get_latest_log(
    event_id: UUID,
    agent_name: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Get the most recent log entry for an event."""
    query = select(AgentLog).where(AgentLog.event_id == event_id)
    
    if agent_name:
        query = query.where(AgentLog.agent_name == agent_name)
    
    query = query.order_by(desc(AgentLog.created_at))
    
    result = await db.execute(query.limit(1))
    log = result.scalar_one_or_none()
    
    if not log:
        raise HTTPException(status_code=404, detail="No logs found")
    
    return log
