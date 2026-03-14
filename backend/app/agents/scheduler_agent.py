"""Scheduler agent implementation with Google AI integration."""
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class SchedulerAgent(BaseAgent):
    """Scheduler agent with Google AI for task orchestration."""
    
    def __init__(self, agent_id: str, name: str, agent_type: str = "scheduler"):
        super().__init__(agent_id, name, agent_type)
        self.add_capability("task_scheduling", "Schedule and prioritize tasks")
        self.add_capability("resource_allocation", "Allocate resources to agents")
        self.add_capability("deadline_monitoring", "Track task deadlines and milestones")
        self.add_capability("swarm_coordination", "Coordinate multi-agent activities")
        self.add_capability("decision_making", "Make strategic decisions using Google AI")
        self.add_capability("event_planning", "Plan and optimize event logistics")
    
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process scheduling tasks using Google AI."""
        task_type = task.get("type", "unknown")
        task_description = task.get("description", "")
        
        self.log_action("task_received", {"type": task_type, "description": task_description})
        
        # Generate scheduling decision
        decision = await self.generate_decision(
            prompt=f"Analyze this scheduling task: {task_description}. "
            f"Consider current agent workloads, deadlines, and dependencies. "
            f"Provide optimal scheduling strategy with timeline and resource allocation.",
            context=self.get_context()
        )
        
        if not decision:
            self.set_status("error")
            return {"status": "error", "error": "No AI decision available"}
        
        try:
            decision_data = json.loads(decision)
            action = decision_data.get("action", "analyze")
            
            if action == "schedule":
                return await self._schedule_task(task, decision_data)
            elif action == "delegate":
                return await self._delegate_task(task, decision_data)
            elif action == "defer":
                return {"status": "deferred", "reason": decision_data.get("reason", "Insufficient resources")}
            else:
                return {"status": "unknown", "reason": "AI decision unclear"}
                
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _schedule_task(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Schedule a task using AI-generated plan."""
        task_id = task.get("task_id", f"sched_task_{datetime.now().timestamp()}")
        
        # Generate detailed schedule using Google AI
        schedule_request = await self.generate_decision(
            prompt=f"Create detailed execution plan for task: {task.get('description', '')}. "
            f"Include specific steps, timeline, dependencies, and required resources. "
            f"Consider agent availability, deadlines, and potential conflicts.",
            context=self.get_context()
        )
        
        try:
            schedule_data = json.loads(schedule_request)
            
            self.log_action("task_scheduled", {"plan": schedule_data})
            self.set_status("executing")
            
            return {
                "task_id": task_id,
                "status": "scheduled",
                "schedule": schedule_data,
                "execution_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _delegate_task(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Delegate task to another agent using AI recommendation."""
        target_agent = decision_data.get("target_agent")
        
        if not target_agent:
            return {"status": "error", "error": "No target agent specified"}
        
        delegation_reason = decision_data.get("reason", "AI recommendation")
        
        self.log_action("task_delegated", {
            "task_id": task.get("task_id"),
            "target_agent": target_agent,
            "reason": delegation_reason
        })
        
        return {
            "task_id": task.get("task_id"),
            "status": "delegated",
            "delegated_to": target_agent,
            "reason": delegation_reason
        }
    
    async def update_status(self, status: str, context: Optional[str] = None) -> None:
        """Update agent status with optional context."""
        self.set_status(status)
        if context:
            self.set_context("status_context", context)
        self.log_action("status_updated", {"status": status, "context": context})
    
    async def get_capabilities(self) -> Dict[str, Any]:
        """Get agent capabilities."""
        return super().get_capabilities()
