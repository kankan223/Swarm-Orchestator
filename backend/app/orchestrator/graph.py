"""LangGraph orchestration graph definition."""
from typing import Dict, Any, List
from uuid import UUID

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.agents import scheduler_agent, email_agent, risk_agent
from app.orchestrator.state import EventSwarmState
from app.orchestrator.approval import approval_gate_node


def create_swarm_graph() -> StateGraph:
    """Create the main swarm orchestration graph."""
    
    # Initialize graph with state type
    workflow = StateGraph(EventSwarmState)
    
    # Add agent nodes
    workflow.add_node("scheduler", scheduler_agent)
    workflow.add_node("email", email_agent)
    workflow.add_node("risk", risk_agent)
    workflow.add_node("approval", approval_gate_node)
    
    # Define entry point
    workflow.set_entry_point("scheduler")
    
    # Define edges - sequential flow with approval gates
    workflow.add_edge("scheduler", "email")
    workflow.add_edge("scheduler", "risk")
    workflow.add_edge("email", "approval")
    workflow.add_edge("risk", "approval")
    workflow.add_edge("approval", END)
    
    # Add conditional edges for dynamic routing
    workflow.add_conditional_edges(
        "scheduler",
        route_after_scheduler,
        {
            "email": "email",
            "risk": "risk",
            "approval": "approval"
        }
    )
    
    return workflow


def route_after_scheduler(state: Dict[str, Any]) -> str:
    """Route after scheduler based on state conditions."""
    
    # Check if there are pending notifications (urgent path)
    pending_notifications = state.get("pending_notifications", [])
    if pending_notifications:
        return "email"
    
    # Check if there are conflicts detected (risk path)
    conflicts = state.get("conflict_log", [])
    if conflicts:
        return "risk"
    
    # Default path - go to approval for next steps
    return "approval"


def compile_graph() -> StateGraph:
    """Compile the graph with checkpointer for persistence."""
    
    workflow = create_swarm_graph()
    
    # Add memory checkpointer for state persistence
    memory = MemorySaver()
    
    # Compile with interrupt before approval for HITL
    compiled_graph = workflow.compile(
        checkpointer=memory,
        interrupt_before=["approval"]
    )
    
    return compiled_graph


# Graph execution context manager
class SwarmExecutionContext:
    """Context manager for swarm graph execution."""
    
    def __init__(self, event_id: UUID):
        self.event_id = event_id
        self.graph = None
        self.config = {"configurable": {"thread_id": str(event_id)}}
    
    async def __aenter__(self):
        """Initialize graph for execution."""
        self.graph = compile_graph()
        return self.graph
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Cleanup graph execution."""
        if self.graph:
            # Cleanup resources if needed
            pass


# Utility functions for graph management
def get_graph_status(thread_id: str) -> Dict[str, Any]:
    """Get current status of graph execution."""
    # This would interface with the checkpointer to get state
    # For now, return mock status
    return {
        "thread_id": thread_id,
        "status": "running",
        "current_node": "scheduler",
        "next_nodes": ["email", "risk", "approval"]
    }


def resume_graph(thread_id: str, approval_decision: Dict[str, Any]) -> StateGraph:
    """Resume graph execution after approval."""
    
    workflow = compile_graph()
    
    # Create config for resuming with specific thread
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }
    
    # The approval decision will be injected into state
    # and the graph will continue from the approval node
    
    return workflow, config
