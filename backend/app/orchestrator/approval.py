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
    state: Dict[str, Any],
    approval_id: str,
    decision: str,
    reason: str = None
) -> Dict[str, Any]:
    """Process an approval decision and update state."""
    
    event_id = state.get("event_id")
    
    # Find the approval item
    approval_queue = state.get("approval_queue", [])
    approval_item = None
    
    for item in approval_queue:
        if item.get("id") == approval_id:
            approval_item = item
            break
    
    if not approval_item:
        await emit_log(
            event_id=event_id,
            agent_name="approval_gate",
            action="approval_not_found",
            message=f"Approval item {approval_id} not found",
            level="error"
        )
        return state
    
    # Update approval status
    approval_item["status"] = decision
    approval_item["reviewed_at"] = "now"
    approval_item["decision"] = decision
    if reason:
        approval_item["reason"] = reason
    
    # Update state
    state["agent_status"]["approval_gate"] = "completed"
    
    # Log the decision
    await emit_log(
        event_id=event_id,
        agent_name="approval_gate",
        action=f"approval_{decision}",
        message=f"Approval {decision}: {approval_item.get('action_type', 'unknown')}",
        level="success" if decision == "approved" else "warning",
        meta_data={
            "approval_id": approval_id,
            "action_type": approval_item.get("action_type"),
            "reason": reason
        }
    )
    
    # Remove processed approval from queue
    updated_queue = [
        item for item in approval_queue 
        if item.get("id") != approval_id
    ]
    state["approval_queue"] = updated_queue
    
    return state


def get_pending_approvals(state: Dict[str, Any]) -> list:
    """Get list of pending approvals for UI display."""
    return state.get("approval_queue", [])


def check_approval_requirements(state: Dict[str, Any]) -> bool:
    """Check if current state requires approval."""
    pending_approvals = state.get("pending_approvals", [])
    return len(pending_approvals) > 0
