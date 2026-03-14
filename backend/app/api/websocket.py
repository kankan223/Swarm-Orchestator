"""WebSocket endpoints for real-time communication."""
import asyncio
import json
import time
from typing import Dict, List, Set
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.redis import redis_client

router = APIRouter()

# Connection manager for WebSocket clients
class ConnectionManager:
    """Manage WebSocket connections by event."""
    
    def __init__(self):
        # Map event_id -> Set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Buffer recent logs for reconnection replay
        self.log_buffers: Dict[str, List[dict]] = {}
        self.buffer_size = 100
    
    async def connect(self, websocket: WebSocket, event_id: str):
        """Accept connection and add to event group."""
        await websocket.accept()
        
        if event_id not in self.active_connections:
            self.active_connections[event_id] = set()
            self.log_buffers[event_id] = []
        
        self.active_connections[event_id].add(websocket)
        
        # Send buffered logs on connect
        if self.log_buffers[event_id]:
            await websocket.send_json({
                "type": "buffer_replay",
                "logs": self.log_buffers[event_id]
            })
    
    def disconnect(self, websocket: WebSocket, event_id: str):
        """Remove connection from event group."""
        if event_id in self.active_connections:
            self.active_connections[event_id].discard(websocket)
            if not self.active_connections[event_id]:
                del self.active_connections[event_id]
                del self.log_buffers[event_id]
    
    async def broadcast(self, event_id: str, message: dict):
        """Broadcast message to all connections for an event."""
        # Add to buffer
        if event_id in self.log_buffers:
            self.log_buffers[event_id].append(message)
            if len(self.log_buffers[event_id]) > self.buffer_size:
                self.log_buffers[event_id].pop(0)
        
        # Send to active connections
        if event_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[event_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            # Clean up disconnected clients
            for conn in disconnected:
                self.active_connections[event_id].discard(conn)


manager = ConnectionManager()


@router.websocket("/events")
async def websocket_events(websocket: WebSocket):
    """WebSocket endpoint for general event updates."""
    await websocket.accept()
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                # Echo back or process message
                await websocket.send_text(json.dumps({
                    "type": "echo",
                    "message": "Received: " + str(message)
                }))
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format"
                }))
    except WebSocketDisconnect:
        print("WebSocket client disconnected from /events")
    except Exception as e:
        print(f"WebSocket error in /events: {e}")
        await websocket.close()


@router.websocket("/logs/{event_id}")
async def websocket_logs(websocket: WebSocket, event_id: str):
    """WebSocket endpoint for real-time agent logs.
    
    Connect to receive live agent activity logs for a specific event.
    Messages are published via Redis pub/sub and broadcast to all connected clients.
    """
    await manager.connect(websocket, event_id)
    
    # Subscribe to Redis channel for this event
    pubsub = redis_client.pubsub()
    channel = f"els:logs:{event_id}"
    pubsub.subscribe(channel)
    
    try:
        while True:
            # Check for Redis messages (non-blocking)
            message = pubsub.get_message(timeout=0.1)
            if message and message["type"] == "message":
                data = json.loads(message["data"])
                await manager.broadcast(event_id, {
                    "type": "log",
                    "data": data
                })
            
            # Check for client messages (ping/pong)
            try:
                client_msg = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=1.0
                )
                # Handle ping
                if client_msg == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                pass
            
            # Small delay to prevent CPU spinning
            await asyncio.sleep(0.01)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, event_id)
        pubsub.unsubscribe(channel)
    except Exception as e:
        manager.disconnect(websocket, event_id)
        pubsub.unsubscribe(channel)
        print(f"WebSocket error: {e}")


@router.websocket("/swarm/{event_id}")
async def websocket_swarm(websocket: WebSocket, event_id: str):
    """WebSocket endpoint for swarm status updates.
    
    Connect to receive real-time swarm graph updates:
    - Agent status changes
    - Edge activations
    - Node highlighting
    - Approval gate notifications
    """
    await manager.connect(websocket, event_id)
    
    try:
        while True:
            # Keep connection alive and wait for status updates
            data = await websocket.receive_text()
            
            # Handle client ping
            if data == "ping":
                await websocket.send_text("pong")
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, event_id)
    except Exception as e:
        manager.disconnect(websocket, event_id)
        print(f"Swarm WebSocket error: {e}")


@router.websocket("/status/{event_id}")
async def websocket_status(websocket: WebSocket, event_id: str):
    """WebSocket endpoint for real-time agent status updates."""
    await manager.connect(websocket, event_id)
    
    # Subscribe to Redis channel for status updates
    pubsub = redis_client.pubsub() if redis_client else None
    if pubsub:
        status_channel = f"els:status:{event_id}"
        pubsub.subscribe(status_channel)
    
    try:
        while True:
            if pubsub:
                # Check for Redis status messages (non-blocking)
                message = pubsub.get_message(timeout=0.1)
                if message and message["type"] == "message":
                    data = json.loads(message["data"])
                    await manager.broadcast(event_id, {
                        "type": "status_update",
                        "data": data
                    })
            
            # Check for client messages (ping/pong)
            try:
                client_msg = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=1.0
                )
                # Handle ping
                if client_msg == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                pass
            
            # Small delay to prevent CPU spinning
            await asyncio.sleep(0.01)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, event_id)
        if pubsub:
            pubsub.unsubscribe(status_channel)
    except Exception as e:
        manager.disconnect(websocket, event_id)
        if pubsub:
            pubsub.unsubscribe(status_channel)
        print(f"Status WebSocket error: {e}")


@router.websocket("/tasks/{event_id}")
async def websocket_tasks(websocket: WebSocket, event_id: str):
    """WebSocket endpoint for real-time task updates."""
    await manager.connect(websocket, event_id)
    
    # Subscribe to Redis channel for task updates
    pubsub = redis_client.pubsub() if redis_client else None
    if pubsub:
        tasks_channel = f"els:tasks:{event_id}"
        pubsub.subscribe(tasks_channel)
    
    try:
        while True:
            if pubsub:
                # Check for Redis task messages (non-blocking)
                message = pubsub.get_message(timeout=0.1)
                if message and message["type"] == "message":
                    data = json.loads(message["data"])
                    await manager.broadcast(event_id, {
                        "type": "task_update",
                        "data": data
                    })
            
            # Check for client messages (ping/pong)
            try:
                client_msg = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=1.0
                )
                # Handle ping
                if client_msg == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                pass
            
            # Small delay to prevent CPU spinning
            await asyncio.sleep(0.01)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, event_id)
        if pubsub:
            pubsub.unsubscribe(tasks_channel)
    except Exception as e:
        manager.disconnect(websocket, event_id)
        if pubsub:
            pubsub.unsubscribe(tasks_channel)
        print(f"Tasks WebSocket error: {e}")


# Helper function to publish agent status updates
async def publish_agent_status(event_id: str, agent_id: str, status: str, details: Dict[str, Any] = None):
    """Publish agent status update to WebSocket."""
    status_data = {
        "type": "agent_status",
        "agent_id": agent_id,
        "status": status,
        "details": details or {},
        "timestamp": time.time(),
    }
    
    try:
        if redis_client is not None:
            redis_client.publish(f"els:status:{event_id}", json.dumps(status_data))
        else:
            print(f"Redis not available, skipping status publish for event {event_id}")
    except Exception as e:
        print(f"Failed to publish agent status to Redis: {str(e)}")

# Helper function to publish task results
async def publish_task_result(event_id: str, task_id: str, result: Dict[str, Any]):
    """Publish task completion result to WebSocket."""
    task_data = {
        "type": "task_result",
        "task_id": task_id,
        "result": result,
        "timestamp": time.time(),
    }
    
    try:
        if redis_client is not None:
            redis_client.publish(f"els:tasks:{event_id}", json.dumps(task_data))
        else:
            print(f"Redis not available, skipping task publish for event {event_id}")
    except Exception as e:
        print(f"Failed to publish task result to Redis: {str(e)}")

# Helper function to publish logs from agents
async def publish_agent_log(event_id: str, agent_name: str, action: str, message: str = None, level: str = "info", duration_ms: int = None):
    """Publish agent log to Redis for WebSocket broadcasting."""
    import time
    
    log_data = {
        "agent": agent_name,
        "action": action,
        "message": message,
        "level": level,
        "duration_ms": duration_ms,
        "timestamp": time.time(),
    }
    
    try:
        if redis_client is not None:
            redis_client.publish(f"els:logs:{event_id}", json.dumps(log_data))
        else:
            print(f"Redis not available, skipping log publish for event {event_id}")
    except Exception as e:
        print(f"Failed to publish agent log to Redis: {str(e)}")
        # Don't raise the exception, just log it and continue
        # This allows the swarm to work even if Redis is not available
