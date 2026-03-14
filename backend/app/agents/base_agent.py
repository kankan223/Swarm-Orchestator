"""Base agent class for Google AI integration."""
import json
import logging
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod

from app.services.google_ai import google_ai_service

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """Base class for all ELS agents with Google AI integration."""
    
    def __init__(self, agent_id: str, name: str, agent_type: str):
        self.agent_id = agent_id
        self.name = name
        self.agent_type = agent_type
        self.google_ai_service = google_ai_service
        self._capabilities = []
        self._status = "idle"
        self._context = {}
    
    @abstractmethod
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process a task - must be implemented by subclasses."""
        pass
    
    @abstractmethod
    async def update_status(self, status: str, context: Optional[str] = None) -> None:
        """Update agent status - must be implemented by subclasses."""
        pass
    
    @abstractmethod
    async def get_capabilities(self) -> Dict[str, Any]:
        """Get agent capabilities - must be implemented by subclasses."""
        pass
    
    def add_capability(self, capability: str, description: str) -> None:
        """Add a capability to the agent."""
        if capability not in self._capabilities:
            self._capabilities.append({
                "name": capability,
                "description": description
            })
            logger.info(f"Added capability {capability} to {self.name}")
    
    def set_status(self, status: str) -> None:
        """Set agent status."""
        old_status = self._status
        self._status = status
        logger.info(f"{self.name} status changed: {old_status} → {status}")
        
        # Publish status update if available
        try:
            from app.api.websocket import publish_agent_status
            # Use asyncio.create_task to avoid blocking
            import asyncio
            asyncio.create_task(publish_agent_status(
                "swarm",  # This would be replaced with actual event_id
                self.agent_id,
                status,
                {"previous_status": old_status}
            ))
        except Exception as e:
            logger.warning(f"Failed to publish status update for {self.name}: {e}")
    
    def set_context(self, key: str, value: Any) -> None:
        """Set context data for the agent."""
        self._context[key] = value
        logger.info(f"{self.name} context updated: {key} = {value}")
    
    def get_status(self) -> str:
        """Get current agent status."""
        return self._status
    
    def get_context(self) -> Dict[str, Any]:
        """Get current agent context."""
        return self._context.copy()
    
    async def generate_decision(
        self, 
        prompt: str, 
        context: Optional[str] = None, 
        temperature: float = 0.7
    ) -> Optional[str]:
        """Generate decision using Google AI."""
        if not self.google_ai_service.is_available():
            logger.warning(f"{self.name} AI service not available for decision making")
            return None
        
        # Build agent-specific context
        agent_context = self._build_context_string(context)
        full_prompt = f"ELS Agent Decision: {self.name} ({self.agent_type})\n\n{agent_context}\n\n{prompt}"
        
        try:
            response = await self.google_ai_service.generate_response(
                prompt=full_prompt,
                context=agent_context,
                temperature=temperature
            )
            
            if response:
                logger.info(f"{self.name} AI decision: {response}")
                return response
            else:
                logger.warning(f"{self.name} AI returned no response")
                return None
                
        except Exception as e:
            logger.error(f"{self.name} AI decision error: {e}")
            return None
    
    def _build_context_string(self, context: Optional[str]) -> str:
        """Build context string for AI prompts."""
        if context:
            return f"Current context: {context}"
        return ""
    
    def log_action(self, action: str, details: Dict[str, Any]) -> None:
        """Log agent action."""
        logger.info(f"{self.name}: {action} - {details}")
