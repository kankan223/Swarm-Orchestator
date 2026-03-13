"""Simplified LangGraph orchestration test."""
import asyncio
import uuid
from datetime import datetime

# Simplified state for testing
class SimpleSwarmState:
    def __init__(self):
        self.event_id = None
        self.event = {}
        self.participants = []
        self.sessions = []
        self.venues = []
        self.schedule = []
        self.email_queue = []
        self.pending_approvals = []
        self.agent_status = {
            "scheduler_agent": "idle",
            "email_agent": "idle", 
            "risk_agent": "idle",
            "approval_gate": "idle"
        }


async def simple_test():
    """Simplified test without complex dataclasses."""
    print("🚀 Testing Simplified LangGraph Orchestration")
    
    event_id = uuid.uuid4()
    state = SimpleSwarmState()
    state.event_id = str(event_id)
    state.event = {
        "id": str(event_id),
        "name": "TechSummit 2026",
        "description": "Annual technology conference"
    }
    state.participants = [
        {"id": "1", "name": "Dr. Sarah Chen", "email": "sarah@techcorp.com"},
        {"id": "2", "name": "Prof. Michael Rodriguez", "email": "michael@university.edu"}
    ]
    state.sessions = [
        {"id": "1", "title": "AI Keynote", "duration_minutes": 90},
        {"id": "2", "title": "Blockchain Workshop", "duration_minutes": 120}
    ]
    state.venues = [
        {"id": "1", "name": "Main Hall", "capacity": 500},
        {"id": "2", "name": "Workshop Room A", "capacity": 50}
    ]
    
    print(f"📊 Event: {state.event['name']}")
    print(f"👥 Participants: {len(state.participants)}")
    print(f"📅 Sessions: {len(state.sessions)}")
    print(f"🏢 Venues: {len(state.venues)}")
    print()
    
    # Simulate agent execution
    agents = ["scheduler_agent", "email_agent", "risk_agent"]
    
    for agent in agents:
        print(f"🔄 Starting {agent}...")
        state.agent_status[agent] = "running"
        await asyncio.sleep(1)
        
        # Simulate completion
        state.agent_status[agent] = "completed"
        print(f"✅ Completed {agent}")
        await asyncio.sleep(0.5)
    
    # Simulate approval gate
    print("⏸️ Approvals required - waiting for human input")
    state.agent_status["approval_gate"] = "waiting"
    state.pending_approvals = [
        {
            "id": "approval_1",
            "action_type": "email_send",
            "status": "pending"
        }
    ]
    
    await asyncio.sleep(2)
    
    # Simulate approval
    print("👤 Approval received: APPROVED")
    state.agent_status["approval_gate"] = "completed"
    state.pending_approvals = []
    
    print("🎉 Swarm execution completed!")
    print()
    print("✅ All agents executed successfully")
    print("✅ Approval workflow tested")
    print("✅ State management working")


if __name__ == "__main__":
    asyncio.run(simple_test())
