"""Simplified FastAPI backend for ELS Demo"""
import asyncio
import uvicorn
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

class SwarmStartRequest(BaseModel):
    config: dict = {}
    user_id: str = "anonymous"

app = FastAPI(
    title="ELS Event Logistics Swarm API",
    description="Multi-agent event management system",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001", "http://localhost:3002", "http://127.0.0.1:3002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock data for demo
EVENTS = [
    {
        "id": "techsummit-2026",
        "name": "TechSummit 2026",
        "description": "Premier technology conference bringing together innovators",
        "start_date": "2026-06-15T09:00:00",
        "end_date": "2026-06-15T18:00:00",
        "venue": "Silicon Valley Convention Center",
        "status": "active"
    },
    {
        "id": "demo-event",
        "name": "Demo Event",
        "description": "Sample event for testing",
        "start_date": "2026-06-01T10:00:00",
        "end_date": "2026-06-01T17:00:00",
        "venue": "Demo Venue",
        "status": "active"
    }
]

PARTICIPANTS = [
    {"id": "1", "name": "Dr. Sarah Chen", "email": "sarah.chen@techcorp.io", "role": "speaker"},
    {"id": "2", "name": "David Chen", "email": "david.chen@vc.firm", "role": "vip"},
    {"id": "3", "name": "Emma Johnson", "email": "emma.j@university.edu", "role": "student"},
    {"id": "4", "name": "Kevin Lee", "email": "kevin.lee@volunteer.tech", "role": "volunteer"},
    {"id": "5", "name": "John Smith", "email": "john.smith@techjournal.com", "role": "press"}
]

SESSIONS = [
    {
        "id": "1",
        "title": "The Future of AI",
        "speaker": "Dr. Sarah Chen",
        "duration_minutes": 60,
        "expected_attendance": 450,
        "track": "AI/ML",
        "session_type": "keynote",
        "assigned_room": "Main Hall",
        "scheduled_start": "2026-06-15T09:00:00",
        "scheduled_end": "2026-06-15T10:00:00"
    },
    {
        "id": "2",
        "title": "Blockchain Beyond Cryptocurrency",
        "speaker": "Raj Patel",
        "duration_minutes": 60,
        "expected_attendance": 70,
        "track": "Blockchain",
        "session_type": "talk",
        "assigned_room": "Conference Room B",
        "scheduled_start": "2026-06-15T11:45:00",
        "scheduled_end": "2026-06-15T12:45:00"
    },
    {
        "id": "3",
        "title": "Cloud-Native Architecture Patterns",
        "speaker": "Dr. Ahmed Hassan",
        "duration_minutes": 60,
        "expected_attendance": 85,
        "track": "Cloud",
        "session_type": "talk",
        "assigned_room": "Conference Room B",
        "scheduled_start": "2026-06-15T12:00:00",
        "scheduled_end": "2026-06-15T13:00:00"
    }
]

# In-memory swarm status store
swarm_statuses = {}

@app.get("/")
async def root():
    return {"message": "ELS Event Logistics Swarm API", "version": "2.0.0"}

@app.get("/api/events")
async def get_events():
    return {"events": EVENTS}

@app.get("/api/events/{event_id}")
async def get_event(event_id: str):
    event = next((e for e in EVENTS if e["id"] == event_id), None)
    if not event:
        return {"error": "Event not found"}
    return event

@app.get("/api/events/{event_id}/participants")
async def get_participants(event_id: str):
    return {"participants": PARTICIPANTS}

@app.get("/api/events/{event_id}/sessions")
async def get_sessions(event_id: str):
    return {"sessions": SESSIONS}

@app.post("/api/swarm/{event_id}/start")
async def start_swarm(event_id: str, request: SwarmStartRequest):
    """Start swarm execution for an event."""
    print(f"Received swarm start request for event: {event_id}")
    print(f"Request body: {request}")
    
    # Validate event exists
    event = next((e for e in EVENTS if e["id"] == event_id), None)
    if not event:
        print(f"Event not found: {event_id}")
        return {"error": "Event not found"}
    
    print(f"Event found: {event['name']}")
    
    agents_active = [
        "scheduler_agent", "email_agent", "social_agent", 
        "volunteer_agent", "risk_agent", "analytics_agent"
    ]
    
    print(f"Starting swarm with agents: {agents_active}")
    
    # Initialize swarm status
    swarm_statuses[event_id] = {
        "event_id": event_id,
        "status": "running",
        "thread_id": f"thread_{event_id}",
        "agent_statuses": {agent: "idle" for agent in agents_active},
        "started_at": "2026-03-13T11:00:00",
        "completed_at": None,
        "current_step": "scheduler",
        "pending_approvals": 0,
        "config": request.config
    }
    
    # Simulate agent status updates via WebSocket
    await broadcast_agent_status(event_id, "scheduler_agent", "thinking")
    await asyncio.sleep(1)
    await broadcast_agent_status(event_id, "scheduler_agent", "awaiting_approval")
    
    return {"message": "Swarm started", "event_id": event_id}

@app.get("/api/swarm/{event_id}/status")
async def get_swarm_status(event_id: str):
    """Get current swarm status and agent states."""
    if event_id not in swarm_statuses:
        # Return idle status if not started
        return {
            "event_id": event_id,
            "status": "idle",
            "thread_id": None,
            "agent_statuses": {
                "scheduler_agent": "idle",
                "email_agent": "idle",
                "social_agent": "idle",
                "risk_agent": "idle",
                "volunteer_agent": "idle",
                "analytics_agent": "idle",
                "approval_gate": "idle",
            },
            "started_at": None,
            "completed_at": None,
            "current_step": None,
            "pending_approvals": 0,
        }
    
    return swarm_statuses[event_id]

@app.post("/api/swarm/{event_id}/pause")
async def pause_swarm(event_id: str):
    """Pause swarm execution."""
    if event_id not in swarm_statuses:
        return {"error": "No swarm found for this event"}
    
    swarm_statuses[event_id]["status"] = "paused"
    return {"message": "Swarm paused", "event_id": event_id}

@app.post("/api/swarm/{event_id}/resume")
async def resume_swarm(event_id: str):
    """Resume swarm execution after pause/approval."""
    if event_id not in swarm_statuses:
        return {"error": "No swarm found for this event"}
    
    swarm_statuses[event_id]["status"] = "running"
    return {"message": "Swarm resumed", "event_id": event_id}

@app.post("/api/swarm/{event_id}/stop")
async def stop_swarm(event_id: str):
    """Stop swarm execution."""
    if event_id not in swarm_statuses:
        return {"error": "No swarm found for this event"}
    
    swarm_statuses[event_id]["status"] = "completed"
    swarm_statuses[event_id]["completed_at"] = "2026-03-13T11:05:00"
    
    return {"message": "Swarm stopped", "event_id": event_id}

@app.get("/api/logs/{event_id}")
async def get_logs(event_id: str):
    """Get agent logs for an event."""
    mock_logs = [
        {
            "id": "log-1",
            "agentName": "scheduler_agent",
            "action": "conflict_detected",
            "message": "Conference Room B double-booked with overlapping sessions",
            "level": "warning",
            "timestamp": "2026-03-13T11:01:00"
        },
        {
            "id": "log-2",
            "agentName": "email_agent",
            "action": "segmentation_complete",
            "message": "Created 5 participant segments for smart email targeting",
            "level": "info",
            "timestamp": "2026-03-13T11:02:00"
        },
        {
            "id": "log-3",
            "agentName": "social_agent",
            "action": "campaign_generated",
            "message": "Generated multi-platform campaign with 15 posts across 3 platforms",
            "level": "success",
            "timestamp": "2026-03-13T11:03:00"
        }
    ]
    return {"logs": mock_logs}

@app.get("/api/approvals/{event_id}")
async def get_approvals(event_id: str):
    """Get pending approvals for an event."""
    mock_approvals = [
        {
            "id": "approval-1",
            "agentId": "email_agent",
            "actionType": "email_campaign",
            "payload": {
                "campaign_name": "TechSummit 2026 Launch",
                "segment": "Speakers",
                "email_count": 10
            },
            "status": "pending",
            "createdAt": "2026-03-13T11:02:30"
        },
        {
            "id": "approval-2",
            "agentId": "social_agent",
            "actionType": "social_campaign",
            "payload": {
                "campaign_name": "TechSummit 2026 Social Media",
                "platforms": ["LinkedIn", "Twitter", "Instagram"],
                "post_count": 15
            },
            "status": "pending",
            "createdAt": "2026-03-13T11:03:30"
        }
    ]
    return {"approvals": mock_approvals}

@app.post("/api/approvals/{approval_id}/approve")
async def approve_action(approval_id: str):
    """Approve a pending action."""
    return {"message": "Action approved", "approval_id": approval_id}

@app.post("/api/approvals/{approval_id}/reject")
async def reject_action(approval_id: str, reason: dict = None):
    """Reject a pending action."""
    return {"message": "Action rejected", "approval_id": approval_id, "reason": reason.get("reason", "No reason provided")}

# WebSocket support
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back or handle real-time updates
            await manager.send_personal_message(f"Echo: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def broadcast_agent_status(event_id: str, agent_id: str, status: str):
    """Broadcast agent status update via WebSocket."""
    message = {
        "type": "agent_status",
        "event_id": event_id,
        "agentId": agent_id,
        "updates": {"status": status},
        "timestamp": "2026-03-13T11:00:00"
    }
    await manager.broadcast(json.dumps(message))

if __name__ == "__main__":
    print("🚀 Starting ELS Demo Backend...")
    print("📊 Available endpoints:")
    print("   • GET /api/events - List events")
    print("   • POST /api/swarm/{event_id}/start - Start swarm")
    print("   • GET /api/swarm/{event_id}/status - Get status")
    print("   • GET /api/logs/{event_id} - Get logs")
    print("   • GET /api/approvals/{event_id} - Get approvals")
    print("   • WS /ws/events - WebSocket for real-time updates")
    print("🔗 Server running on: http://localhost:8000")
    
    uvicorn.run("main-demo:app", host="0.0.0.0", port=8000, reload=True)
