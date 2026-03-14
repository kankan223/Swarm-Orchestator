"""Email agent implementation with Google AI integration."""
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class EmailAgent(BaseAgent):
    """Email agent with Google AI for communication and coordination."""
    
    def __init__(self, agent_id: str, name: str, agent_type: str = "email"):
        super().__init__(agent_id, name, agent_type)
        self.add_capability("email_composition", "Compose and send professional emails")
        self.add_capability("template_management", "Manage email templates and personalization")
        self.add_capability("contact_management", "Handle contact lists and relationships")
        self.add_capability("communication_tracking", "Track all communications")
        self.add_capability("ai_enhancement", "Use AI to improve email effectiveness")
    
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process email-related tasks using Google AI."""
        task_type = task.get("type", "unknown")
        task_description = task.get("description", "")
        
        self.log_action("task_received", {"type": task_type, "description": task_description})
        
        # Generate email-specific decision
        decision = await self.generate_decision(
            prompt=f"Process this email task: {task_description}. "
            f"Consider tone, audience, urgency, and required actions. "
            f"Generate professional email content with proper formatting.",
            context=self.get_context()
        )
        
        if not decision:
            self.set_status("error")
            return {"status": "error", "error": "No AI decision available"}
        
        try:
            decision_data = json.loads(decision)
            action = decision_data.get("action", "compose")
            
            if action == "compose":
                return await self._compose_email(task, decision_data)
            elif action == "send":
                return await self._send_email(task, decision_data)
            elif action == "track":
                return await self._track_communication(task, decision_data)
            else:
                return {"status": "unknown", "reason": "AI decision unclear"}
                
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _compose_email(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Compose email using Google AI."""
        task_id = task.get("task_id", f"email_task_{datetime.now().timestamp()}")
        
        composition_request = await self.generate_decision(
            prompt=f"Compose professional email for: {task.get('description', '')}. "
            f"Include subject, body, recipients, and call to action if needed. "
            f"Use ELS brand guidelines and professional tone.",
            context=self.get_context()
        )
        
        try:
            composition_data = json.loads(composition_request)
            
            self.log_action("email_composed", {"task_id": task_id, "composition": composition_data})
            self.set_status("executing")
            
            return {
                "task_id": task_id,
                "status": "composed",
                "email_content": composition_data,
                "ready_to_send": True
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _send_email(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send email using Google AI."""
        task_id = task.get("task_id", f"email_task_{datetime.now().timestamp()}")
        
        # Get email content from composition
        composition_data = task.get("email_content", {})
        if not composition_data.get("ready_to_send"):
            return {"status": "error", "error": "Email not ready to send"}
        
        send_request = await self.generate_decision(
            prompt=f"Send this email: {composition_data.get('subject', 'No Subject')}. "
            f"Verify recipients, content, and timing. "
            f"Use ELS communication protocols.",
            context=self.get_context()
        )
        
        try:
            send_data = json.loads(send_request)
            
            self.log_action("email_sent", {"task_id": task_id, "send_data": send_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "sent",
                "send_data": send_data
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _track_communication(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Track communication using Google AI."""
        task_id = task.get("task_id", f"email_track_{datetime.now().timestamp()}")
        
        tracking_request = await self.generate_decision(
            prompt=f"Track this email communication: {task.get('description', '')}. "
            f"Log delivery status, opens, clicks, and responses.",
            context=self.get_context()
        )
        
        try:
            tracking_data = json.loads(tracking_request)
            
            self.log_action("communication_tracked", {"task_id": task_id, "tracking": tracking_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "tracked",
                "tracking_data": tracking_data
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def update_status(self, status: str, context: Optional[str] = None) -> None:
        """Update agent status with optional context."""
        self.set_status(status)
        if context:
            self.set_context("status_context", context)
        self.log_action("status_updated", {"status": status, "context": context})
    
    async def get_capabilities(self) -> Dict[str, Any]:
        """Get agent capabilities."""
        return super().get_capabilities()
