"""Agent registry for managing all ELS agent types."""
import logging
from typing import Dict, Any, Optional, Type, List
from datetime import datetime

from app.agents.base_agent import BaseAgent
from app.agents.scheduler_agent import SchedulerAgent
from app.agents.email_agent import EmailAgent
from app.agents.social_agent import SocialAgent
from app.agents.risk_agent import RiskAgent
from app.agents.analytics_agent import AnalyticsAgent

logger = logging.getLogger(__name__)

class AgentRegistry:
    """Registry for managing all ELS agents with their configurations."""
    
    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {}
        self._agent_types: Dict[str, Type[BaseAgent]] = {
            "scheduler": SchedulerAgent,
            "email": EmailAgent,
            "social": SocialAgent,
            "risk": RiskAgent,
            "analytics": AnalyticsAgent,
        }
    
    def register_agent(self, agent_id: str, agent_type: str, name: str, config: Dict[str, Any] = None) -> BaseAgent:
        """Register a new agent instance."""
        if agent_type not in self._agent_types:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        agent_class = self._agent_types[agent_type]
        
        # Create agent instance
        agent = agent_class(agent_id=agent_id, name=name, agent_type=agent_type)
        
        # Apply configuration if provided
        if config:
            for key, value in config.items():
                if hasattr(agent, f"set_{key}"):
                    getattr(agent, f"set_{key}")(value)
        
        # Store agent
        self._agents[agent_id] = agent
        
        logger.info(f"Registered {agent_type} agent: {name} ({agent_id})")
        return agent
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get agent by ID."""
        return self._agents.get(agent_id)
    
    def get_agents_by_type(self, agent_type: str) -> List[BaseAgent]:
        """Get all agents of a specific type."""
        return [agent for agent in self._agents.values() if agent.agent_type == agent_type]
    
    def get_all_agents(self) -> Dict[str, BaseAgent]:
        """Get all registered agents."""
        return self._agents.copy()
    
    def update_agent_config(self, agent_id: str, config: Dict[str, Any]) -> bool:
        """Update agent configuration."""
        agent = self.get_agent(agent_id)
        if not agent:
            return False
        
        try:
            for key, value in config.items():
                if hasattr(agent, f"set_{key}"):
                    getattr(agent, f"set_{key}")(value)
            
            logger.info(f"Updated configuration for {agent.agent_type} agent: {agent.name} ({agent.agent_id})")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update agent {agent_id}: {e}")
            return False
    
    def remove_agent(self, agent_id: str) -> bool:
        """Remove agent from registry."""
        if agent_id in self._agents:
            del self._agents[agent_id]
            logger.info(f"Removed agent: {agent_id}")
            return True
        
        return False
