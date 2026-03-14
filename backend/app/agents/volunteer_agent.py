"""Volunteer coordination agent with Google AI integration."""
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class VolunteerAgent(BaseAgent):
    """Volunteer coordination agent with Google AI for community engagement."""
    
    def __init__(self, agent_id: str, name: str):
        super().__init__(agent_id, name, "volunteer")
        self.add_capability("volunteer_management", "Coordinate volunteer activities")
        self.add_capability("event_coordination", "Organize volunteer participation")
        self.add_capability("skill_matching", "Match volunteers to appropriate tasks")
        self.add_capability("communication", "Manage volunteer communications")
        self.add_capability("engagement_tracking", "Track volunteer engagement metrics")
        self.add_capability("ai_enhancement", "Use AI to optimize volunteer coordination")
    
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process volunteer coordination tasks using Google AI."""
        task_type = task.get("type", "unknown")
        task_description = task.get("description", "")
        
        self.log_action("task_received", {"type": task_type, "description": task_description})
        
        # Generate volunteer coordination decision
        decision = await self.generate_decision(
            prompt=f"Process this volunteer task: {task_description}. "
            f"Consider volunteer availability, skills, and event requirements. "
            f"Provide optimal assignment strategy and communication plan.",
            context=self.get_context()
        )
        
        if not decision:
            self.set_status("error")
            return {"status": "error", "error": "No AI decision available"}
        
        try:
            decision_data = json.loads(decision)
            action = decision_data.get("action", "coordinate")
            
            if action == "coordinate":
                return await self._coordinate_volunteers(task, decision_data)
            elif action == "communicate":
                return await self._communicate_with_volunteers(task, decision_data)
            elif action == "schedule":
                return await self._schedule_volunteer_activities(task, decision_data)
            else:
                return {"status": "unknown", "reason": "AI decision unclear"}
                
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _coordinate_volunteers(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Coordinate volunteers using Google AI."""
        task_id = task.get("task_id", f"volunteer_coord_{datetime.now().timestamp()}")
        
        coordination_request = await self.generate_decision(
            prompt=f"Coordinate volunteers for: {task.get('description', '')}. "
            f"Consider volunteer availability, skills, locations, and shift preferences. "
            f"Provide optimal assignment strategy and communication plan.",
            context=self.get_context()
        )
        
        try:
            coordination_data = json.loads(coordination_request)
            
            self.log_action("volunteers_coordinated", {"task_id": task_id, "coordination": coordination_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "coordinated",
                "coordination": coordination_data,
                "assignments": coordination_data.get("assignments", {})
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _communicate_with_volunteers(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Communicate with volunteers using Google AI."""
        task_id = task.get("task_id", f"volunteer_comm_{datetime.now().timestamp()}")
        
        communication_request = await self.generate_decision(
            prompt=f"Communicate with volunteers for: {task.get('description', '')}. "
            f"Create clear, engaging message with proper tone and call to action. "
            f"Use ELS communication guidelines and volunteer motivation strategies.",
            context=self.get_context()
        )
        
        try:
            communication_data = json.loads(communication_request)
            
            self.log_action("volunteers_communicated", {"task_id": task_id, "communication": communication_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "communicated",
                "message": communication_data,
                "next_action": communication_data.get("next_action", "follow_up")
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _schedule_volunteer_activities(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Schedule volunteer activities using Google AI."""
        task_id = task.get("task_id", f"volunteer_schedule_{datetime.now().timestamp()}")
        
        schedule_request = await self.generate_decision(
            prompt=f"Schedule volunteer activities for: {task.get('description', '')}. "
            f"Consider event logistics, volunteer availability, and skill requirements. "
            f"Provide detailed timeline, shift assignments, and engagement activities.",
            context=self.get_context()
        )
        
        try:
            schedule_data = json.loads(schedule_request)
            
            self.log_action("activities_scheduled", {"task_id": task_id, "schedule": schedule_data})
            self.set_status("scheduled")
            
            return {
                "task_id": task_id,
                "status": "scheduled",
                "schedule": schedule_data,
                "activities": schedule_data.get("activities", [])
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
