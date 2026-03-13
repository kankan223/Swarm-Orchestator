"""Swarm control API endpoints."""
from datetime import datetime
from typing import Dict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.event import Event
from app.schemas.swarm import SwarmStartRequest, SwarmStatusResponse

router = APIRouter()

# In-memory swarm status store (would be Redis in production)
swarm_statuses: Dict[str, dict] = {}


@router.post("/{event_id}/start", response_model=SwarmStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def start_swarm(
    event_id: str,
    request: SwarmStartRequest,
    db: AsyncSession = Depends(get_db)
):
    """Start swarm execution for an event."""
    
    # Validate event exists - handle both string IDs and demo events
    try:
        if event_id == "demo-event" or event_id == "techsummit-2026":
            # For demo events, create a mock event object
            from app.models.event import Event
            event = Event(
                id=event_id,
                name="TechSummit 2026" if "techsummit" in event_id else "Demo Event",
                description="Demo event for testing",
                start_date=datetime(2026, 6, 15),
                end_date=datetime(2026, 6, 15),
                venue="Demo Venue",
                status="active"
            )
        else:
            # Try to convert to UUID for real events
            event_uuid = UUID(event_id)
            result = await db.execute(select(Event).where(Event.id == event_uuid))
            event = result.scalar_one_or_none()
            
            if not event:
                raise HTTPException(status_code=404, detail="Event not found")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid event ID format")
    
    # Check if already running
    if event_id in swarm_statuses and swarm_statuses[event_id]["status"] == "running":
        raise HTTPException(status_code=409, detail="Swarm already running for this event")
    
    # Extract config from request
    config = request.config or {}
    agents_active = config.get("agents_active", [
        "scheduler_agent", "email_agent", "social_agent", 
        "volunteer_agent", "risk_agent", "analytics_agent"
    ])
    
    # Initialize swarm status with config
    swarm_statuses[event_id] = {
        "event_id": event_id,
        "status": "running",
        "thread_id": f"thread_{event_id}",
        "agent_statuses": {agent: "idle" for agent in agents_active},
        "started_at": datetime.utcnow(),
        "completed_at": None,
        "current_step": "scheduler",
        "pending_approvals": 0,
        "config": config,
        "user_id": request.user_id
    }
    
    # In real implementation, this would trigger LangGraph execution
    # For now, return accepted status
    return SwarmStatusResponse(**swarm_statuses[event_id])


@router.post("/{event_id}/pause")
async def pause_swarm(event_id: str):
    """Pause swarm execution."""
    if event_id not in swarm_statuses:
        raise HTTPException(status_code=404, detail="No swarm found for this event")
    
    swarm_statuses[event_id]["status"] = "paused"
    
    return {"message": "Swarm paused", "event_id": event_id}


@router.post("/{event_id}/resume")
async def resume_swarm(event_id: str):
    """Resume swarm execution after pause/approval."""
    if event_id not in swarm_statuses:
        raise HTTPException(status_code=404, detail="No swarm found for this event")
    
    swarm_statuses[event_id]["status"] = "running"
    
    # In real implementation, this would resume LangGraph from checkpoint
    return {"message": "Swarm resumed", "event_id": event_id}


@router.get("/{event_id}/status", response_model=SwarmStatusResponse)
async def get_swarm_status(event_id: str):
    """Get current swarm status and agent states."""
    if event_id not in swarm_statuses:
        # Return idle status if not started
        return SwarmStatusResponse(
            event_id=event_id,
            status="idle",
            thread_id=None,
            agent_statuses={
                "scheduler": "idle",
                "email_agent": "idle",
                "social_agent": "idle",
                "risk_agent": "idle",
                "volunteer_agent": "idle",
                "analytics_agent": "idle",
                "approval_gate": "idle",
            },
            started_at=None,
            completed_at=None,
            current_step=None,
            pending_approvals=0,
        )
    
    return SwarmStatusResponse(**swarm_statuses[event_id])


@router.post("/{event_id}/stop")
async def stop_swarm(event_id: str):  # Changed from UUID to str
    """Stop swarm execution."""
    if event_id not in swarm_statuses:
        raise HTTPException(status_code=404, detail="No swarm found for this event")
    
    swarm_statuses[event_id]["status"] = "completed"
    swarm_statuses[event_id]["completed_at"] = datetime.utcnow()
    
    return {"message": "Swarm stopped", "event_id": event_id}
