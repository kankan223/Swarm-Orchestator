"""Test LangGraph orchestration without database dependencies."""
import asyncio
import uuid
from datetime import datetime

# Mock implementations for testing
async def mock_build_initial_state(event_id):
    """Mock initial state building."""
    return {
        "event_id": str(event_id),
        "event": {
            "id": str(event_id),
            "name": "TechSummit 2026",
            "description": "Annual technology conference",
            "start_date": "2026-06-15T09:00:00",
            "end_date": "2026-06-15T18:00:00",
            "location": "San Francisco Convention Center"
        },
        "participants": [
            {
                "id": "1",
                "name": "Dr. Sarah Chen",
                "email": "sarah.chen@techcorp.com",
                "role": "speaker"
            },
            {
                "id": "2", 
                "name": "Prof. Michael Rodriguez",
                "email": "m.rodriguez@university.edu",
                "role": "speaker"
            }
        ],
        "sessions": [
            {
                "id": "1",
                "title": "The Future of AI in Enterprise",
                "session_type": "keynote",
                "duration_minutes": 90,
                "expected_attendance": 450
            },
            {
                "id": "2",
                "title": "Hands-on Blockchain Development",
                "session_type": "workshop", 
                "duration_minutes": 120,
                "expected_attendance": 45
            }
        ],
        "venues": [
            {
                "id": "1",
                "name": "Main Hall",
                "capacity": 500
            },
            {
                "id": "2",
                "name": "Workshop Room A",
                "capacity": 50
            }
        ],
        "schedule": [],
        "email_queue": [],
        "pending_approvals": [],
        "agent_status": {
            "scheduler_agent": "idle",
            "email_agent": "idle",
            "risk_agent": "idle",
            "approval_gate": "idle"
        }
    }


async def test_graph_execution():
    """Test full graph execution."""
    print("🚀 Testing LangGraph Orchestration")
    
    event_id = uuid.uuid4()
    
    try:
        # Import here to avoid circular imports in test
        from app.orchestrator.graph import create_swarm_graph, compile_graph
        
        # Build initial state
        initial_state = await mock_build_initial_state(event_id)
        
        # Compile graph
        graph = compile_graph()
        
        print(f"📊 Event: {initial_state['event']['name']}")
        print(f"👥 Participants: {len(initial_state['participants'])}")
        print(f"📅 Sessions: {len(initial_state['sessions'])}")
        print(f"🏢 Venues: {len(initial_state['venues'])}")
        print()
        
        # Execute graph
        print("⚡ Starting graph execution...")
        
        config = {"configurable": {"thread_id": str(event_id)}}
        
        async for event in graph.astream(initial_state, config):
            event_type = event.get("event", "unknown")
            
            if event_type == "on_node_start":
                node_data = event.get("data", {})
                node_name = node_data.get("node", "unknown")
                print(f"🔄 Starting {node_name}...")
                
            elif event_type == "on_node_end":
                node_data = event.get("data", {})
                node_name = node_data.get("node", "unknown")
                print(f"✅ Completed {node_name}")
                
            elif event_type == "__interrupt__":
                print("⏸️ Execution interrupted - waiting for approval")
                
                # Mock approval after 2 seconds
                await asyncio.sleep(2)
                
                # In real implementation, this would wait for external approval
                print("👤 Simulating approval: APPROVED")
                
                # Continue execution (in real implementation, this would be resume from checkpoint)
                continue
                
            elif "agent_logs" in event:
                for log in event["agent_logs"]:
                    level_icon = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "error": "❌"}
                    print(f"{level_icon.get(log.get('level', 'info'), 'ℹ️')} {log.get('agent_name', 'unknown')}: {log.get('message', '')}")
        
        print()
        print("🎉 Graph execution completed!")
        
    except Exception as e:
        print(f"❌ Graph execution failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_graph_execution())
