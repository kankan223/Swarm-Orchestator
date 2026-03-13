"""
ELS LangGraph Orchestration - The Brain
Implements StateGraph with Human-in-the-Loop gates for Email & Social agents
"""

from typing import Dict, List, Optional, TypedDict, Any
from datetime import datetime
import asyncio
import json
import uuid
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI

# Import agent implementations
from app.agents.email_v2 import email_agent_v2
from app.agents.social_v2 import social_agent_v2
from app.agents.scheduler import scheduler_agent
from app.agents.risk_simple import risk_detection_agent
from app.agents.analytics_simple import analytics_agent

# Import state schemas
from app.schemas.swarm import SwarmStartRequest, SwarmStatusResponse

class EventSwarmState(TypedDict):
    """Shared state for all agents in the swarm"""
    # Event data
    event_id: str
    event: Dict[str, Any]
    participants: List[Dict[str, Any]]
    sessions: List[Dict[str, Any]]
    rooms: List[Dict[str, Any]]
    
    # Agent outputs
    schedule: List[Dict[str, Any]]
    social_posts: List[Dict[str, Any]]
    email_queue: List[Dict[str, Any]]
    volunteer_schedule: List[Dict[str, Any]]
    analytics: Dict[str, Any]
    
    # System state
    pending_approvals: List[Dict[str, Any]]
    pending_notifications: List[Dict[str, Any]]
    conflict_log: List[Dict[str, Any]]
    risk_flags: List[Dict[str, Any]]
    agent_logs: List[Dict[str, Any]]
    agent_status: Dict[str, str]
    
    # Orchestration
    current_agent: str
    interrupt_reason: Optional[str]
    last_updated: datetime

class WorkflowOrchestrator:
    """Main orchestrator for ELS swarm intelligence"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.1,
            max_tokens=2000
        )
        self.memory = MemorySaver()
        self.graph = None
        self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph workflow with human-in-the-loop gates"""
        
        # Create StateGraph
        workflow = StateGraph(EventSwarmState)
        
        # Add agent nodes
        workflow.add_node("scheduler", self.scheduler_node)
        workflow.add_node("email", self.email_node)
        workflow.add_node("social", self.social_node)
        workflow.add_node("risk", self.risk_node)
        workflow.add_node("analytics", self.analytics_node)
        workflow.add_node("approval_gate", self.approval_gate_node)
        
        # Define entry point
        workflow.set_entry_point("scheduler")
        
        # Add conditional routing
        workflow.add_conditional_edges(
            "scheduler",
            self.route_after_scheduler,
            {
                "email": "email",
                "social": "social", 
                "risk": "risk",
                "approval": "approval_gate"
            }
        )
        
        # Email agent path (with approval gate)
        workflow.add_edge("email", "approval_gate")
        
        # Social agent path (with approval gate)  
        workflow.add_edge("social", "approval_gate")
        
        # Approval gate routing
        workflow.add_conditional_edges(
            "approval_gate",
            self.route_after_approval,
            {
                "risk": "risk",
                "analytics": "analytics",
                "end": END
            }
        )
        
        # Risk to Analytics
        workflow.add_edge("risk", "analytics")
        
        # Analytics to END
        workflow.add_edge("analytics", END)
        
        # Compile with memory and interrupts
        self.graph = workflow.compile(
            checkpointer=self.memory,
            interrupt_before=["email", "social"]  # Human-in-the-loop gates
        )
    
    async def scheduler_node(self, state: EventSwarmState) -> EventSwarmState:
        """Scheduler agent node - generates schedule and detects conflicts"""
        print("🧠 Scheduler Agent: Starting scheduling process...")
        
        # Update agent status
        state["agent_status"]["scheduler"] = "running"
        state["current_agent"] = "scheduler"
        
        try:
            # Call scheduler agent
            result = await scheduler_agent(state)
            
            # Update state with results
            state["schedule"] = result.get("schedule", [])
            state["conflict_log"] = result.get("conflict_log", [])
            state["agent_status"]["scheduler"] = "completed"
            
            # Log completion
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "scheduler",
                "level": "info",
                "message": f"Generated schedule with {len(state['schedule'])} sessions",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
            
            print(f"✅ Scheduler: Completed with {len(state['schedule'])} sessions")
            
        except Exception as e:
            print(f"❌ Scheduler Error: {str(e)}")
            state["agent_status"]["scheduler"] = "error"
            
            # Log error
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "scheduler", 
                "level": "error",
                "message": f"Scheduling failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
        
        state["last_updated"] = datetime.now()
        return state
    
    async def email_node(self, state: EventSwarmState) -> EventSwarmState:
        """Email agent node - generates personalized emails"""
        print("📧 Email Agent: Starting email generation...")
        
        # Update agent status
        state["agent_status"]["email"] = "running"
        state["current_agent"] = "email"
        
        try:
            # Call email agent
            result = await email_agent_v2(state)
            
            # Update state with results
            state["email_queue"] = result.get("email_queue", [])
            
            # Create approval items
            approvals = []
            for email in state["email_queue"]:
                approval = {
                    "id": str(uuid.uuid4()),
                    "agent_id": "email",
                    "action_type": "send_email",
                    "payload": {
                        "subject": email.get("subject"),
                        "recipient_preview": email.get("recipient_email")[:20] + "...",
                        "preview": email.get("body")[:100] + "..."
                    },
                    "status": "pending",
                    "created_at": datetime.now().isoformat()
                }
                approvals.append(approval)
            
            state["pending_approvals"].extend(approvals)
            state["agent_status"]["email"] = "awaiting_approval"
            
            # Log completion
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "email",
                "level": "info", 
                "message": f"Generated {len(state['email_queue'])} emails awaiting approval",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
            
            print(f"✅ Email: Generated {len(state['email_queue'])} emails for approval")
            
        except Exception as e:
            print(f"❌ Email Error: {str(e)}")
            state["agent_status"]["email"] = "error"
            
            # Log error
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "email",
                "level": "error",
                "message": f"Email generation failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
        
        state["last_updated"] = datetime.now()
        return state
    
    async def social_node(self, state: EventSwarmState) -> EventSwarmState:
        """Social media agent node - generates campaign content"""
        print("📱 Social Agent: Starting social media campaign generation...")
        
        # Update agent status
        state["agent_status"]["social"] = "running"
        state["current_agent"] = "social"
        
        try:
            # Call social agent
            result = await social_agent_v2(state)
            
            # Update state with results
            state["social_posts"] = result.get("social_posts", [])
            
            # Create approval items
            approvals = []
            for post in state["social_posts"]:
                approval = {
                    "id": str(uuid.uuid4()),
                    "agent_id": "social",
                    "action_type": "publish_post",
                    "payload": {
                        "platform": post.get("platform"),
                        "post_type": post.get("post_type"),
                        "content_preview": post.get("content")[:100] + "...",
                        "hashtags": post.get("hashtags", [])
                    },
                    "status": "pending",
                    "created_at": datetime.now().isoformat()
                }
                approvals.append(approval)
            
            state["pending_approvals"].extend(approvals)
            state["agent_status"]["social"] = "awaiting_approval"
            
            # Log completion
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "social",
                "level": "info",
                "message": f"Generated {len(state['social_posts'])} social posts awaiting approval",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
            
            print(f"✅ Social: Generated {len(state['social_posts'])} posts for approval")
            
        except Exception as e:
            print(f"❌ Social Error: {str(e)}")
            state["agent_status"]["social"] = "error"
            
            # Log error
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "social",
                "level": "error",
                "message": f"Social media generation failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
        
        state["last_updated"] = datetime.now()
        return state
    
    async def risk_node(self, state: EventSwarmState) -> EventSwarmState:
        """Risk detection agent node"""
        print("⚠️ Risk Agent: Starting risk analysis...")
        
        # Update agent status
        state["agent_status"]["risk"] = "running"
        state["current_agent"] = "risk"
        
        try:
            # Call risk agent
            result = await risk_detection_agent(state)
            
            # Update state with results
            state["risk_flags"] = result.get("risk_flags", [])
            state["agent_status"]["risk"] = "completed"
            
            # Log completion
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "risk",
                "level": "info",
                "message": f"Detected {len(state['risk_flags'])} risk flags",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
            
            print(f"✅ Risk: Detected {len(state['risk_flags'])} risk flags")
            
        except Exception as e:
            print(f"❌ Risk Error: {str(e)}")
            state["agent_status"]["risk"] = "error"
            
            # Log error
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "risk",
                "level": "error",
                "message": f"Risk analysis failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
        
        state["last_updated"] = datetime.now()
        return state
    
    async def analytics_node(self, state: EventSwarmState) -> EventSwarmState:
        """Analytics agent node"""
        print("📊 Analytics Agent: Starting analytics generation...")
        
        # Update agent status
        state["agent_status"]["analytics"] = "running"
        state["current_agent"] = "analytics"
        
        try:
            # Call analytics agent
            result = await analytics_agent(state)
            
            # Update state with results
            state["analytics"] = result.get("analytics", {})
            state["agent_status"]["analytics"] = "completed"
            
            # Log completion
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "analytics",
                "level": "info",
                "message": "Generated analytics dashboard",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
            
            print("✅ Analytics: Generated dashboard analytics")
            
        except Exception as e:
            print(f"❌ Analytics Error: {str(e)}")
            state["agent_status"]["analytics"] = "error"
            
            # Log error
            log_entry = {
                "id": str(uuid.uuid4()),
                "agent_id": "analytics",
                "level": "error",
                "message": f"Analytics generation failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
                "duration_ms": 0
            }
            state["agent_logs"].append(log_entry)
        
        state["last_updated"] = datetime.now()
        return state
    
    async def approval_gate_node(self, state: EventSwarmState) -> EventSwarmState:
        """Human-in-the-loop approval gate"""
        print("🛑 Approval Gate: Waiting for human approval...")
        
        # Update status
        state["agent_status"]["approval_gate"] = "waiting"
        state["current_agent"] = "approval_gate"
        state["interrupt_reason"] = "awaiting_human_approval"
        
        # Log waiting state
        log_entry = {
            "id": str(uuid.uuid4()),
            "agent_id": "approval_gate",
            "level": "info",
            "message": f"Paused. {len(state['pending_approvals'])} items awaiting organizer approval.",
            "timestamp": datetime.now().isoformat(),
            "duration_ms": 0
        }
        state["agent_logs"].append(log_entry)
        
        state["last_updated"] = datetime.now()
        return state
    
    def route_after_scheduler(self, state: EventSwarmState) -> str:
        """Route after scheduler based on state"""
        # Check if there are pending notifications (urgent emails)
        if state.get("pending_notifications"):
            return "email"
        
        # Check if there are sessions (proceed with social media)
        if state.get("sessions"):
            return "social"
        
        # Default to risk analysis
        return "risk"
    
    def route_after_approval(self, state: EventSwarmState) -> str:
        """Route after approval based on remaining work"""
        # Check if there are still pending approvals
        pending_count = len([a for a in state.get("pending_approvals", []) if a["status"] == "pending"])
        
        if pending_count > 0:
            # Still waiting for more approvals
            return "approval_gate"
        
        # All approvals processed, continue to risk
        return "risk"
    
    async def execute_swarm(self, event_id: str, initial_state: EventSwarmState, config: Optional[RunnableConfig] = None):
        """Execute the full swarm workflow"""
        print(f"🚀 Starting ELS Swarm for event: {event_id}")
        
        # Initialize config if not provided
        if config is None:
            config = RunnableConfig(
                thread_id=f"swarm_{event_id}",
                recursion_limit=50
            )
        
        # Execute the graph
        async for event in self.graph.astream(initial_state, config):
            yield event
            
        print(f"✅ ELS Swarm completed for event: {event_id}")
    
    async def resume_swarm(self, event_id: str, approval_decision: Dict[str, Any], config: Optional[RunnableConfig] = None):
        """Resume swarm after human approval"""
        print(f"🔄 Resuming ELS Swarm for event: {event_id}")
        
        # Initialize config if not provided
        if config is None:
            config = RunnableConfig(
                thread_id=f"swarm_{event_id}",
                recursion_limit=50
            )
        
        # Apply approval decision to state
        # This would update the pending_approvals based on the decision
        
        # Resume execution
        async for event in self.graph.astream(None, config):
            yield event
            
        print(f"✅ ELS Swarm resumed and completed for event: {event_id}")

# Global orchestrator instance
orchestrator = WorkflowOrchestrator()
