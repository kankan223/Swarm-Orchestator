"""Human-in-the-loop approval gate for LangGraph."""
from typing import Dict, Any
from uuid import UUID

from app.agents.base import emit_log


async def approval_gate_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Approval gate node that pauses execution for human review."""
    
    event_id = state.get("event_id")
    pending_approvals = state.get("pending_approvals", [])
    
    # Check if there are pending approvals
    if pending_approvals:
        # Update agent status to waiting
        if "agent_status" not in state:
            state["agent_status"] = {}
        
        state["agent_status"]["approval_gate"] = "waiting"
        
        await emit_log(
            event_id=event_id,
            agent_name="approval_gate",
            action="waiting_for_approval",
            message=f"Paused. {len(pending_approvals)} items awaiting organizer approval.",
            level="info"
        )
        
        # Add approval items to state for frontend display
        state["approval_queue"] = pending_approvals
        
        # Return state unchanged - this will trigger the interrupt
        return state
    else:
        # No approvals needed, continue execution
        state["agent_status"]["approval_gate"] = "completed"
        
        await emit_log(
            event_id=event_id,
            agent_name="approval_gate",
            action="no_approval_needed",
            message="No approvals required, continuing execution.",
            level="success"
        )
        
        return state


async def process_approval_decision(
    approval_id: str,
    decision: str,
    reason: str = None
) -> Dict[str, Any]:
    """Process an approval decision and return result."""
    
    try:
        # For now, return a mock result since we don't have state management
        # This will be integrated with proper state management later
        result = {
            "approval_id": approval_id,
            "decision": decision,
            "reason": reason,
            "status": "processed",
            "message": f"Approval {approval_id} {decision} successfully"
        }
        
        return result
        
    except Exception as e:
        return {
            "approval_id": approval_id,
            "decision": decision,
            "status": "error",
            "error": str(e)
        }


def get_pending_approvals(state: Dict[str, Any]) -> list:
    """Get list of pending approvals for UI display."""
    return state.get("approval_queue", [])


def check_approval_requirements(state: Dict[str, Any]) -> bool:
    """Check if current state requires approval."""
    pending_approvals = state.get("pending_approvals", [])
    return len(pending_approvals) > 0
