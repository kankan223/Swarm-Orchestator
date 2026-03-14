"""Risk assessment and mitigation agent with Google AI integration."""
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class RiskAgent(BaseAgent):
    """Risk assessment and mitigation agent with Google AI for event safety."""
    
    def __init__(self, agent_id: str, name: str, agent_type: str = "risk"):
        super().__init__(agent_id, name, agent_type)
        self.add_capability("risk_assessment", "Analyze and evaluate risks")
        self.add_capability("mitigation_planning", "Develop risk mitigation strategies")
        self.add_capability("compliance_monitoring", "Ensure regulatory compliance")
        self.add_capability("incident_response", "Handle risk incidents and emergencies")
        self.add_capability("safety_protocols", "Implement safety procedures")
        self.add_capability("ai_enhancement", "Use AI for risk prediction and analysis")
    
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process risk assessment tasks using Google AI."""
        task_type = task.get("type", "unknown")
        task_description = task.get("description", "")
        
        self.log_action("task_received", {"type": task_type, "description": task_description})
        
        # Generate risk assessment decision
        decision = await self.generate_decision(
            prompt=f"Assess this risk scenario: {task_description}. "
            f"Identify potential risks, probability, impact, and mitigation strategies. "
            f"Provide comprehensive risk analysis with actionable recommendations.",
            context=self.get_context()
        )
        
        if not decision:
            self.set_status("error")
            return {"status": "error", "error": "No AI decision available"}
        
        try:
            decision_data = json.loads(decision)
            action = decision_data.get("action", "assess")
            
            if action == "assess":
                return await self._assess_risk(task, decision_data)
            elif action == "mitigate":
                return await self._mitigate_risk(task, decision_data)
            elif action == "monitor":
                return await self._monitor_risk(task, decision_data)
            else:
                return {"status": "unknown", "reason": "AI decision unclear"}
                
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _assess_risk(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess risk using Google AI."""
        task_id = task.get("task_id", f"risk_assess_{datetime.now().timestamp()}")
        
        assessment_request = await self.generate_decision(
            prompt=f"Conduct comprehensive risk assessment: {task.get('description', '')}. "
            f"Analyze probability, severity, potential impact, and mitigation costs. "
            f"Use ELS risk matrix and quantitative analysis methods.",
            context=self.get_context()
        )
        
        try:
            assessment_data = json.loads(assessment_request)
            
            self.log_action("risk_assessed", {"task_id": task_id, "assessment": assessment_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "assessed",
                "assessment": assessment_data,
                "risk_level": assessment_data.get("risk_level", "medium"),
                "mitigation_plan": assessment_data.get("mitigation_plan", [])
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _mitigate_risk(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Mitigate risk using Google AI."""
        task_id = task.get("task_id", f"risk_mitigate_{datetime.now().timestamp()}")
        
        mitigation_request = await self.generate_decision(
            prompt=f"Develop risk mitigation plan: {task.get('description', '')}. "
            f"Provide step-by-step mitigation actions with timeline and resource requirements. "
            f"Use ELS safety protocols and incident response procedures.",
            context=self.get_context()
        )
        
        try:
            mitigation_data = json.loads(mitigation_request)
            
            self.log_action("risk_mitigated", {"task_id": task_id, "mitigation": mitigation_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "mitigated",
                "mitigation": mitigation_data,
                "implementation": mitigation_data.get("implementation", [])
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _monitor_risk(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Monitor risk using Google AI."""
        task_id = task.get("task_id", f"risk_monitor_{datetime.now().timestamp()}")
        
        monitoring_request = await self.generate_decision(
            prompt=f"Monitor risk scenarios: {task.get('description', '')}. "
            f"Track risk indicators, early warning signs, and mitigation effectiveness. "
            f"Provide continuous risk assessment and alert recommendations.",
            context=self.get_context()
        )
        
        try:
            monitoring_data = json.loads(monitoring_request)
            
            self.log_action("risk_monitored", {"task_id": task_id, "monitoring": monitoring_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "monitored",
                "monitoring": monitoring_data,
                "alerts": monitoring_data.get("alerts", [])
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
