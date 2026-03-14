"""Social media agent with Google AI integration."""
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from app.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class SocialAgent(BaseAgent):
    """Social media agent with Google AI for content creation and engagement."""
    
    def __init__(self, agent_id: str, name: str):
        super().__init__(agent_id, name, "social")
        self.add_capability("content_creation", "Create social media content")
        self.add_capability("platform_management", "Manage multiple social platforms")
        self.add_capability("engagement_optimization", "Optimize content for engagement")
        self.add_capability("trend_analysis", "Analyze social media trends")
        self.add_capability("community_building", "Foster online community engagement")
        self.add_capability("ai_enhancement", "Use AI to enhance social media effectiveness")
    
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process social media tasks using Google AI."""
        task_type = task.get("type", "unknown")
        task_description = task.get("description", "")
        
        self.log_action("task_received", {"type": task_type, "description": task_description})
        
        # Generate social media decision
        decision = await self.generate_decision(
            prompt=f"Process this social media task: {task_description}. "
            f"Consider platform, audience, content type, and engagement strategy. "
            f"Create compelling content with proper hashtags and timing.",
            context=self.get_context()
        )
        
        if not decision:
            self.set_status("error")
            return {"status": "error", "error": "No AI decision available"}
        
        try:
            decision_data = json.loads(decision)
            action = decision_data.get("action", "create")
            
            if action == "create":
                return await self._create_content(task, decision_data)
            elif action == "schedule":
                return await self._schedule_content(task, decision_data)
            elif action == "analyze":
                return await self._analyze_performance(task, decision_data)
            else:
                return {"status": "unknown", "reason": "AI decision unclear"}
                
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _create_content(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create social media content using Google AI."""
        task_id = task.get("task_id", f"social_task_{datetime.now().timestamp()}")
        
        creation_request = await self.generate_decision(
            prompt=f"Create engaging social media content: {task.get('description', '')}. "
            f"Include platform-specific formatting, hashtags, and visual elements. "
            f"Use ELS brand voice and engagement strategies.",
            context=self.get_context()
        )
        
        try:
            creation_data = json.loads(creation_request)
            
            self.log_action("content_created", {"task_id": task_id, "content": creation_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "created",
                "content": creation_data,
                "platform": decision_data.get("platform", "unknown"),
                "ready_to_publish": True
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _schedule_content(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Schedule social media content using Google AI."""
        task_id = task.get("task_id", f"social_schedule_{datetime.now().timestamp()}")
        
        schedule_request = await self.generate_decision(
            prompt=f"Schedule this social media content: {task.get('description', '')}. "
            f"Consider optimal timing, audience activity, and platform algorithms. "
            f"Provide detailed schedule with hashtags and engagement tactics.",
            context=self.get_context()
        )
        
        try:
            schedule_data = json.loads(schedule_request)
            
            self.log_action("content_scheduled", {"task_id": task_id, "schedule": schedule_data})
            self.set_status("scheduled")
            
            return {
                "task_id": task_id,
                "status": "scheduled",
                "schedule": schedule_data,
                "publish_time": decision_data.get("publish_time", datetime.now().isoformat())
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
    
    async def _analyze_performance(self, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze social media performance using Google AI."""
        task_id = task.get("task_id", f"social_analytics_{datetime.now().timestamp()}")
        
        analysis_request = await self.generate_decision(
            prompt=f"Analyze social media performance: {task.get('description', '')}. "
            f"Review engagement metrics, reach, sentiment, and ROI. "
            f"Provide actionable insights for improvement.",
            context=self.get_context()
        )
        
        try:
            analysis_data = json.loads(analysis_request)
            
            self.log_action("performance_analyzed", {"task_id": task_id, "analysis": analysis_data})
            self.set_status("completed")
            
            return {
                "task_id": task_id,
                "status": "analyzed",
                "analysis": analysis_data,
                "recommendations": analysis_data.get("recommendations", [])
            }
            
        except Exception as e:
            self.set_status("error")
            return {"status": "error", "error": str(e)}
