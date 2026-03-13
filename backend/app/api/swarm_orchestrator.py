"""Swarm API endpoints for LangGraph orchestration."""
from typing import Dict, Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

from app.orchestrator.graph import compile_graph, SwarmExecutionContext
from app.orchestrator.state_builder import build_initial_state
from app.orchestrator.approval import process_approval_decision
from app.api.websocket import publish_agent_log


router = APIRouter(prefix="/swarm", tags=["swarm"])


class SwarmStartRequest(BaseModel):
    event_id: str
    config: Dict[str, Any] = {}
    user_id: Optional[str] = None
    
    class Config:
        schema_extra = {
            "example": {
                "event_id": "demo-event",
                "config": {"timeout": 300, "max_agents": 10},
                "user_id": "user_123"
            }
        }


class SwarmStatusResponse(BaseModel):
    event_id: str
    status: str
    current_node: str
    agent_status: Dict[str, str]
    pending_approvals: int
    active_agents: int
    completed_agents: int


# In-memory storage for active swarm runs
active_swarm_runs: Dict[str, SwarmExecutionContext] = {}


@router.post("/{event_id}/start")
async def start_swarm(
    event_id: str,
    background_tasks: BackgroundTasks
) -> Dict[str, Any]:
    """Start swarm execution for an event."""
    
    try:
        # For demo events, use a mock UUID
        if event_id == "demo-event":
            from uuid import uuid4
            event_uuid = uuid4()
        else:
            try:
                event_uuid = UUID(event_id)
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid event ID format")
        
        # Build initial state with config from request
        # Create default request object since we're not accepting it as parameter
        request_config = {
            "timeout": 300,
            "max_agents": 10,
            "enable_real_time": True
        }
        
        if event_id == "demo-event":
            # For demo events, create mock initial state without database lookup
            initial_state = {
                "event_id": str(event_uuid),
                "event": {
                    "id": "demo-event",
                    "name": "TechSummit 2026 (Demo)",
                    "description": "Demo event for testing swarm functionality"
                },
                "participants": [],
                "sessions": [],
                "venues": [],
                "schedule": [],
                "email_queue": [],
                "social_posts": [],
                "pending_approvals": [],
                "pending_notifications": [],
                "conflict_log": [],
                "risk_flags": [],
                "agent_logs": [],
                "agent_status": {
                    "scheduler_agent": "idle",
                    "email_agent": "idle", 
                    "social_agent": "idle",
                    "volunteer_agent": "idle",
                    "risk_agent": "idle",
                    "analytics_agent": "idle",
                    "approval_gate": "idle"
                },
                "config": request_config
            }
        else:
            initial_state = await build_initial_state(event_uuid, request_config)
        
        # Create execution context
        context = SwarmExecutionContext(event_uuid)
        
        # Store active run
        active_swarm_runs[event_id] = context
        
        # Start graph execution in background
        try:
            background_tasks.add_task(execute_swarm_graph, event_uuid, initial_state)
            print(f"Background task started for event {event_id}")
        except Exception as e:
            print(f"Error starting background task for event {event_id}: {str(e)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Failed to start swarm execution: {str(e)}")
        
        # Publish start event
        try:
            await publish_agent_log(
                event_id=event_id,
                agent_name="system",
                action="swarm_start",
                message=f"Swarm execution started",
                level="info"
            )
            print(f"Start event published for event {event_id}")
        except Exception as e:
            print(f"Error publishing start event for event {event_id}: {str(e)}")
            import traceback
            traceback.print_exc()
        
        return {
            "status": "started",
            "event_id": event_id,
            "thread_id": str(event_uuid),
            "user_id": "anonymous",
            "config": request_config,
            "message": "Swarm execution initiated"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start swarm: {str(e)}")


@router.post("/{event_id}/pause")
async def pause_swarm(event_id: str) -> Dict[str, Any]:
    """Pause swarm execution for an event."""
    
    if event_id not in active_swarm_runs:
        raise HTTPException(status_code=404, detail="No active swarm for this event")
    
    try:
        context = active_swarm_runs[event_id]
        # Pause logic would go here
        await publish_agent_log(
            event_id=event_id,
            agent_name="system",
            action="swarm_pause",
            message="Swarm execution paused",
            level="info"
        )
        
        return {"status": "paused", "event_id": event_id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to pause swarm: {str(e)}")


@router.post("/{event_id}/resume")
async def resume_swarm(event_id: str) -> Dict[str, Any]:
    """Resume swarm execution for an event."""
    
    if event_id not in active_swarm_runs:
        raise HTTPException(status_code=404, detail="No active swarm for this event")
    
    try:
        context = active_swarm_runs[event_id]
        # Resume logic would go here
        await publish_agent_log(
            event_id=event_id,
            agent_name="system",
            action="swarm_resume",
            message="Swarm execution resumed",
            level="info"
        )
        
        return {"status": "resumed", "event_id": event_id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to resume swarm: {str(e)}")


@router.post("/{event_id}/stop")
async def stop_swarm(event_id: str) -> Dict[str, Any]:
    """Stop swarm execution for an event."""
    
    if event_id not in active_swarm_runs:
        raise HTTPException(status_code=404, detail="No active swarm for this event")
    
    try:
        context = active_swarm_runs[event_id]
        # Stop logic would go here
        await publish_agent_log(
            event_id=event_id,
            agent_name="system",
            action="swarm_stop",
            message="Swarm execution stopped",
            level="info"
        )
        
        # Remove from active runs
        del active_swarm_runs[event_id]
        
        return {"status": "stopped", "event_id": event_id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop swarm: {str(e)}")


@router.get("/{event_id}/status")
async def get_swarm_status(event_id: str) -> SwarmStatusResponse:
    """Get current status of swarm execution for an event."""
    
    if event_id not in active_swarm_runs:
        raise HTTPException(status_code=404, detail="No active swarm for this event")
    
    try:
        context = active_swarm_runs[event_id]
        
        # Mock status data
        return SwarmStatusResponse(
            event_id=event_id,
            status="running",
            current_node="agent_execution",
            agent_status={
                "scheduler_agent": "running",
                "email_agent": "idle",
                "social_agent": "idle",
                "volunteer_agent": "idle",
                "risk_agent": "idle",
                "analytics_agent": "idle"
            },
            pending_approvals=0,
            active_agents=1,
            completed_agents=0
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")


@router.post("/approval/{approval_id}")
async def process_approval(
    approval_id: str,
    decision: str,
    reason: str = None
) -> Dict[str, Any]:
    """Process an approval request."""
    
    try:
        result = await process_approval_decision(approval_id, decision, reason)
        
        await publish_agent_log(
            event_id="system",
            agent_name="system",
            action="approval_processed",
            message=f"Approval {approval_id} {decision}",
            level="info"
        )
        
        return {
            "status": "processed",
            "approval_id": approval_id,
            "decision": decision,
            "result": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process approval: {str(e)}")


async def execute_swarm_graph(event_id: UUID, initial_state: Dict[str, Any]):
    """Execute the swarm graph in background."""
    
    try:
        # Mock execution for now
        print(f"Mock swarm execution started for event {event_id}")
        # Simulate some work
        import asyncio
        await asyncio.sleep(2)
        print(f"Mock swarm execution completed for event {event_id}")
    except Exception as e:
        print(f"Error in mock swarm execution for event {event_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        # Don't re-raise the exception, just log it
        return None
