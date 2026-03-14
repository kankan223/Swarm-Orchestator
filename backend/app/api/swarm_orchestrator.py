"""Swarm API endpoints for LangGraph orchestration."""
from typing import Dict, Any, Optional
from uuid import UUID, uuid4
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import logging
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.orchestrator.graph import create_swarm_graph, SwarmExecutionContext
from app.orchestrator.state import build_initial_state
from app.orchestrator.approval import process_approval_decision
from app.api.websocket import publish_agent_log
from app.services.scheduler import scheduler_service
from app.services.google_ai import google_ai_service
from app.schemas.swarm import SwarmStartRequest, SwarmStatusResponse
from app.agents.registry import AgentRegistry

router = APIRouter(prefix="/swarm", tags=["swarm"])

logger = logging.getLogger(__name__)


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
    request: SwarmStartRequest,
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
        
        # Use new scheduler service instead of direct LangGraph execution
        result = await scheduler_service.start_swarm(event_id, request.config)
        
        # Create initial state for graph execution
        initial_state = {
            "event_id": event_id,
            "event": request.config.get("event", {}),
            "participants": [],
            "sessions": [],
            "rooms": [],
            "schedule": [],
            "social_posts": [],
            "email_queue": [],
            "volunteer_schedule": [],
            "analytics": {},
            "pending_approvals": [],
            "pending_notifications": [],
            "conflict_log": [],
            "risk_flags": [],
            "agent_logs": [],
            "agent_status": {},
            "current_agent": "scheduler",
            "interrupt_reason": None,
            "last_updated": ""
        }
        
        # Dynamically create agents from registry based on configuration
        agent_registry = AgentRegistry()
        agents = []
        
        # Get agent types from request config if no agents from scheduler
        agent_types = request.config.get("agents", ["scheduler", "email", "risk", "social", "analytics"])
        
        for i, agent_type in enumerate(agent_types):
            agent_id = f"{event_id}-{agent_type}-{i}"
            agent_name = f"{agent_type.title()} Agent"
            
            try:
                agent = agent_registry.register_agent(
                    agent_id=agent_id,
                    agent_type=agent_type,
                    name=agent_name,
                    config={}
                )
                agents.append(agent)
                logger.info(f"Registered {agent_type} agent: {agent_name}")
            except ValueError as e:
                logger.warning(f"Failed to register {agent_type} agent: {e}")
                # Skip unknown agent types
                continue
        
        # Log swarm start
        await publish_agent_log(event_id, "system", f"Swarm {event_id} started with {len(agents)} dynamic agents")
        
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
            "config": request.config,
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


@router.post("/{event_id}/tasks")
async def submit_task(event_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
    """Submit a task to the swarm for processing."""
    
    if event_id not in active_swarm_runs:
        raise HTTPException(status_code=404, detail="No active swarm for this event")
    
    try:
        # Generate task ID if not provided
        task_id = task.get("task_id", str(uuid4()))
        task["task_id"] = task_id
        
        # Add task to scheduler queue
        from app.core.redis import enqueue_task
        queue_name = f"swarm:{event_id}:tasks"
        task_result = enqueue_task(queue_name, task)
        
        if task_result:
            # Log task submission
            await publish_agent_log(
                event_id=event_id,
                agent_name="system",
                action="task_submitted",
                message=f"Task {task_id} submitted for processing",
                level="info"
            )
            
            return {
                "status": "submitted",
                "task_id": task_id,
                "queue_position": task_result,
                "message": "Task submitted successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to queue task")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit task: {str(e)}")


@router.post("/{event_id}/feedback")
async def submit_feedback(event_id: str, feedback: Dict[str, Any]) -> Dict[str, Any]:
    """Submit feedback for agent actions."""
    
    try:
        # Log feedback
        await publish_agent_log(
            event_id=event_id,
            agent_name="user_feedback",
            action="feedback_received",
            message=feedback.get("message", ""),
            level="info"
        )
        
        # Process feedback logic here
        feedback_type = feedback.get("type", "general")
        
        if feedback_type == "agent_correction":
            # Forward to specific agent
            agent_id = feedback.get("agent_id")
            if agent_id:
                await publish_agent_log(
                    event_id=event_id,
                    agent_name=agent_id,
                    action="feedback_received",
                    message=feedback.get("correction", ""),
                    level="warning"
                )
        
        return {
            "status": "received",
            "feedback_id": str(uuid4()),
            "message": "Feedback processed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process feedback: {str(e)}")


@router.get("/{event_id}/agents")
async def get_agent_status(event_id: str) -> Dict[str, Any]:
    """Get current status of all agents in the swarm."""
    
    if event_id not in active_swarm_runs:
        raise HTTPException(status_code=404, detail="No active swarm for this event")
    
    try:
        # Get agent status from scheduler
        swarm_status = await scheduler_service.get_swarm_status(event_id)
        
        if swarm_status:
            return {
                "event_id": event_id,
                "agents": swarm_status.get("agent_states", {}),
                "active_agents": swarm_status.get("active_agents", 0),
                "completed_agents": swarm_status.get("completed_agents", 0),
                "last_heartbeat": swarm_status.get("last_heartbeat"),
                "status": swarm_status.get("status")
            }
        else:
            # Return mock status if scheduler not available
            return {
                "event_id": event_id,
                "agents": {
                    "scheduler_agent": "idle",
                    "email_agent": "idle", 
                    "risk_agent": "idle",
                    "social_agent": "idle",
                    "analytics_agent": "idle"
                },
                "active_agents": 0,
                "completed_agents": 0,
                "status": "active"
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get agent status: {str(e)}")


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
