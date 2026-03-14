"""Enhanced Swarm Scheduler with Google AI integration."""
import asyncio
import json
import logging
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.redis import enqueue_task, get_task
from app.services.google_ai import google_ai_service
from app.orchestrator.state import EventSwarmState
from app.orchestrator.graph import create_swarm_graph
from app.schemas.swarm import SwarmStartRequest, SwarmStatusResponse

logger = logging.getLogger(__name__)

class SchedulerService:
    """Enhanced scheduler service with Google AI integration."""
    
    def __init__(self):
        self.active_swarm_id: Optional[str] = None
        self.swarm_states: Dict[str, EventSwarmState] = {}
        self.agent_tasks: Dict[str, List[Dict[str, Any]]] = {}
        self.heartbeat_interval = 30  # seconds
        self._shutdown_event = asyncio.Event()
    
    async def start_swarm(
        self, 
        event_id: str, 
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Start a new swarm with Google AI-enhanced orchestration."""
        try:
            # Generate initial swarm configuration using Google AI
            swarm_config = await self._generate_swarm_config(event_id, config)
            
            # Create swarm state
            swarm_state = EventSwarmState(
                event_id=event_id,
                current_node="scheduler",
                status="active",
                agent_status={},
                task_queue=[],
                completed_tasks=[],
                pending_approvals=[],
                active_agents=0,
                completed_agents=0,
                start_time=datetime.now().isoformat()
            )
            
            # Store swarm state
            self.swarm_states[event_id] = swarm_state
            
            # Initialize task queue
            task_queue = f"swarm:{event_id}:tasks"
            
            # Schedule periodic heartbeat
            asyncio.create_task(self._heartbeat_loop(event_id))
            
            # Publish swarm start status
            from app.api.websocket import publish_agent_status
            await publish_agent_status(event_id, "swarm", "active", {
                "agents_created": len(swarm_config.get('agents', [])),
                "config": swarm_config
            })
            
            logger.info(f"Started swarm {event_id} with {len(swarm_config.get('agents', []))} agents")
            
            return {
                "swarm_id": event_id,
                "config": swarm_config,
                "status": "active",
                "agents": swarm_config.get("agents", [])
            }
            
        except Exception as e:
            logger.error(f"Failed to start swarm {event_id}: {e}")
            raise
    
    async def _generate_swarm_config(self, event_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate swarm configuration using Google AI."""
        agents_config = config.get("agents", [])
        
        # Use Google AI to generate agent configurations
        agent_configs = []
        for i, agent_type in enumerate(agents_config):
            if not google_ai_service.is_available():
                # Fallback configuration when AI is not available
                agent_config = {
                    "name": f"{agent_type.title()} Agent",
                    "type": agent_type,
                    "description": f"ELS {agent_type} agent for neural cartography operations",
                    "capabilities": [f"{agent_type}_operations", "decision_making", "coordination"],
                    "decision_framework": "rule_based",
                    "integration_points": ["scheduler", "websocket"]
                }
            else:
                agent_config_str = await google_ai_service.generate_response(
                    prompt=f"Generate an ELS {agent_type} agent configuration for neural cartography. "
                    f"Agent should be specialized in {agent_type.replace('_', ' ').upper()} operations. "
                    f"Include capabilities, decision-making protocols, and integration patterns for the ELS platform. "
                    f"Provide configuration in JSON format with fields: name, description, capabilities, decision_framework, integration_points.",
                    context=f"Event ID: {event_id}, Agent Type: {agent_type}"
                )
                
                if agent_config_str:
                    try:
                        agent_config = json.loads(agent_config_str)
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse {agent_type} agent config, using fallback")
                        agent_config = {
                            "name": f"{agent_type.title()} Agent",
                            "type": agent_type,
                            "description": f"ELS {agent_type} agent",
                            "capabilities": [f"{agent_type}_operations"],
                            "decision_framework": "rule_based",
                            "integration_points": ["scheduler"]
                        }
                else:
                    logger.warning(f"AI service unavailable for {agent_type} agent config")
                    continue
            
            agent_configs.append(agent_config)
            logger.info(f"Generated {agent_type} agent: {agent_config.get('name', 'Unknown')}")
        
        return {"agents": agent_configs}
    
    async def _heartbeat_loop(self, event_id: str):
        """Periodic heartbeat to maintain swarm health."""
        while not self._shutdown_event.is_set():
            try:
                # Update swarm heartbeat
                await self._update_swarm_heartbeat(event_id)
                
                # Process any pending tasks
                await self._process_task_queue(event_id)
                
                await asyncio.sleep(self.heartbeat_interval)
            except asyncio.CancelledError:
                logger.info(f"Heartbeat loop for {event_id} cancelled")
                break
            except Exception as e:
                logger.error(f"Heartbeat loop error for {event_id}: {e}")
                await asyncio.sleep(5)  # Brief delay before retry
    
    async def _update_swarm_heartbeat(self, event_id: str):
        """Update swarm heartbeat with Google AI analysis."""
        if event_id not in self.swarm_states:
            return
        
        swarm_state = self.swarm_states[event_id]
        
        try:
            if google_ai_service.is_available():
                # Generate heartbeat data using Google AI
                heartbeat_data = await google_ai_service.generate_response(
                    prompt=f"Analyze ELS swarm {event_id} heartbeat and provide status update. "
                    f"Current state: {len(swarm_state.agent_status)} agents, "
                    f"Active agents: {swarm_state.active_agents}, "
                    f"Completed tasks: {len(swarm_state.completed_tasks)}. "
                    f"Provide JSON with: status, recommendations, next_actions.",
                    context=f"Swarm ID: {event_id}"
                )
                
                if heartbeat_data:
                    try:
                        heartbeat_update = json.loads(heartbeat_data)
                        swarm_state["status"] = heartbeat_update.get("status", "active")
                        swarm_state["last_heartbeat"] = datetime.now().isoformat()
                        
                        # Publish heartbeat
                        from app.api.websocket import publish_agent_log
                        await publish_agent_log(event_id, "system", f"Heartbeat: {heartbeat_update.get('message', 'Status updated')}")
                        
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse heartbeat data for {event_id}")
                        # Set fallback heartbeat
                        swarm_state["last_heartbeat"] = datetime.now().isoformat()
                else:
                    # Fallback heartbeat if AI service returns None
                    swarm_state["last_heartbeat"] = datetime.now().isoformat()
                    logger.info(f"Fallback heartbeat for {event_id}")
            else:
                # Fallback heartbeat when AI service unavailable
                swarm_state["last_heartbeat"] = datetime.now().isoformat()
                logger.info(f"AI service unavailable - fallback heartbeat for {event_id}")
            
        except Exception as e:
            logger.error(f"Failed to update heartbeat for {event_id}: {e}")
            # Set fallback heartbeat
            swarm_state["last_heartbeat"] = datetime.now().isoformat()
    
    async def _process_task_queue(self, event_id: str):
        """Process tasks from the queue using Google AI decision making."""
        task_queue = f"swarm:{event_id}:tasks"
        max_iterations = 10  # Prevent infinite loop
        
        for _ in range(max_iterations):
            try:
                # Get task from queue
                task_data = get_task(task_queue, timeout=1)
                if not task_data:
                    break
                
                task = json.loads(task_data)
                task_id = task.get("task_id", str(uuid.uuid4()))
                
                # Use Google AI to process task
                task_result = await self._process_task_with_ai(event_id, task)
                
                # Update agent states based on task result
                await self._update_agent_states_from_task(event_id, task_result)
                
                logger.info(f"Processed task {task_id} for swarm {event_id}")
                
            except Exception as e:
                logger.error(f"Error processing task queue for {event_id}: {e}")
                await asyncio.sleep(1)
                break
    
    async def _process_task_with_ai(self, event_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process individual task using Google AI intelligence."""
        task_type = task.get("type", "unknown")
        task_description = task.get("description", "")
        
        if not google_ai_service.is_available():
            # Fallback processing when AI is not available
            return {
                "task_id": task.get("task_id", str(uuid.uuid4())),
                "status": "executed",
                "action": "fallback_processing",
                "reason": "AI service unavailable - using rule-based processing",
                "updated_agents": [],
                "updated_states": {}
            }
        
        # Generate AI decision for task processing
        ai_decision = await google_ai_service.generate_response(
            prompt=f"ELS Task Processing Decision for {task_type}. "
            f"Task: {task_description}. "
            f"Analyze requirements and provide step-by-step execution plan. "
            f"Consider current swarm state and agent capabilities. "
            f"Provide JSON with: action, parameters, expected_outcome.",
            context=f"Swarm {event_id}, Task: {task_id}"
        )
        
        try:
            decision_data = json.loads(ai_decision)
            
            # Execute the AI's recommended action
            action = decision_data.get("action", "analyze")
            
            if action == "execute":
                return await self._execute_task(event_id, task, decision_data)
            elif action == "delegate":
                return await self._delegate_task(event_id, task, decision_data)
            elif action == "defer":
                return {"status": "deferred", "reason": decision_data.get("reason", "Awaiting better conditions")}
            else:
                return {"status": "unknown", "reason": "AI decision unclear"}
                
        except Exception as e:
            logger.error(f"AI processing error for task {task.get('task_id', 'unknown')}: {e}")
            return {"status": "error", "error": str(e)}
    
    async def _execute_task(self, event_id: str, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute task with Google AI guidance."""
        task_id = task.get("task_id", str(uuid.uuid4()))
        execution_plan = decision_data.get("execution_plan", {})
        
        # Update agent state to executing
        for agent_id in execution_plan.get("agents", []):
            if agent_id in self.swarm_states[event_id].agent_status:
                self.swarm_states[event_id].agent_status[agent_id] = "executing"
                
                # Publish agent status update
                from app.api.websocket import publish_agent_status
                await publish_agent_status(event_id, agent_id, "executing", {
                    "task_id": task_id,
                    "plan": execution_plan
                })
        
        result = {
            "task_id": task_id,
            "status": "executing",
            "execution_plan": execution_plan,
            "start_time": datetime.now().isoformat()
        }
        
        # Publish task result
        from app.api.websocket import publish_task_result
        await publish_task_result(event_id, task_id, result)
        
        # Log task execution
        from app.api.websocket import publish_agent_log
        await publish_agent_log(event_id, "system", f"Executing task {task_id}: {task.get('type', 'unknown')}")
        
        return result
    
    async def _delegate_task(self, event_id: str, task: Dict[str, Any], decision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Delegate task to another agent with AI recommendation."""
        target_agent = decision_data.get("target_agent")
        delegation_reason = decision_data.get("reason", "AI recommendation")
        
        if not target_agent:
            return {"status": "failed", "error": "No target agent specified"}
        
        # Update target agent state
        if target_agent in self.swarm_states[event_id].agent_status:
            self.swarm_states[event_id].agent_status[target_agent] = "delegated"
        
        result = {
            "task_id": task.get("task_id", str(uuid.uuid4())),
            "status": "delegated",
            "delegated_to": target_agent,
            "reason": delegation_reason
        }
        
        # Log delegation
        from app.api.websocket import publish_agent_log
        await publish_agent_log(event_id, "system", f"Delegated task {task.get('task_id', 'unknown')} to {target_agent}: {delegation_reason}")
        
        return result
    
    async def _update_agent_states_from_task(self, event_id: str, task_result: Dict[str, Any]):
        """Update agent states based on task completion."""
        task_id = task_result.get("task_id", str(uuid.uuid4()))
        status = task_result.get("status", "unknown")
        
        if status == "completed":
            # Mark agent as idle if task completed
            for agent_id in task_result.get("updated_agents", []):
                if agent_id in self.swarm_states[event_id].agent_states:
                    self.swarm_states[event_id].agent_states[agent_id].status = "idle"
        
        elif status == "executing":
            # Mark agent as executing if task is in progress
            for agent_id in task_result.get("updated_agents", []):
                if agent_id in self.swarm_states[event_id].agent_status:
                    self.swarm_states[event_id].agent_status[agent_id] = "executing"
        
        # Log state updates
        from app.api.websocket import publish_agent_log
        for agent_id in task_result.get("updated_agents", []):
            await publish_agent_log(event_id, agent_id, f"State updated to {task_result.get('updated_states', {}).get(agent_id, 'unknown')}")
    
    async def get_swarm_status(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Get current swarm status."""
        if event_id not in self.swarm_states:
            return None
        
        swarm_state = self.swarm_states[event_id]
        
        return {
            "swarm_id": event_id,
            "status": swarm_state["status"],
            "current_node": swarm_state["current_node"],
            "agent_states": swarm_state["agent_status"],
            "active_agents": swarm_state["active_agents"],
            "completed_agents": swarm_state["completed_agents"],
            "pending_approvals": swarm_state["pending_approvals"],
            "last_heartbeat": swarm_state["last_heartbeat"],
            "start_time": swarm_state["start_time"]
        }
    
    async def shutdown(self, event_id: str):
        """Gracefully shutdown swarm."""
        if event_id in self.swarm_states:
            self.swarm_states[event_id]["status"] = "shutdown"
        
        self._shutdown_event.set()
        logger.info(f"Swarm {event_id} shutdown initiated")
        
        def stop_heartbeat():
            self._shutdown_event.set()
        
        # Schedule heartbeat stop
        asyncio.create_task(stop_heartbeat())
        
        # Wait for heartbeat loop to finish
        await asyncio.sleep(2)
        
        logger.info(f"Swarm {event_id} shutdown complete")

# Global scheduler service instance
scheduler_service = SchedulerService()
