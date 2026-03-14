"""Google AI integration service for ELS Neural Cartography."""
import os
import json
import logging
from typing import Dict, Any, Optional
from google import generativeai as genai
from google.generativeai import GenerativeModel
from pydantic import BaseModel
from app.core.config import settings

logger = logging.getLogger(__name__)

class GoogleAIService:
    """Google AI service for agent interactions and decision making."""
    
    def __init__(self):
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Google AI client with error handling."""
        try:
            if not settings.GOOGLE_API_KEY:
                logger.warning("GOOGLE_API_KEY environment variable not set - Google AI service will be disabled")
                self.client = None
                return False
            
            self.client = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                google_api_key=settings.GOOGLE_API_KEY,
                generation_config={
                    "temperature": 0.7,
                    "top_p": 0.8,
                    "top_k": 40,
                    "max_output_tokens": 2048,
                }
            )
            logger.info("Google AI client initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Google AI client: {e}")
            self.client = None
            return False
    
    async def generate_response(
        self, 
        prompt: str, 
        context: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Optional[str]:
        """Generate response using Google AI with ELS context."""
        if not self.client:
            logger.error("Google AI client not initialized")
            return None
        
        try:
            # Build ELS context for the AI
            els_context = self._build_els_context(context)
            
            # Generate response
            response = await self.client.generate_content_async(
                prompt=f"ELS Neural Cartography Context: {els_context}\n\n{prompt}",
                generation_config=genai.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                )
            )
            
            return response.text if response else None
            
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return None
    
    def _build_els_context(self, context: Optional[str]) -> str:
        """Build context string for ELS operations."""
        base_context = (
            "You are an AI agent in the Event Logistics Swarm (ELS) system, "
            "a sophisticated neural cartography platform for orchestrating complex multi-agent events. "
            "Your role is to provide intelligent decision support, task analysis, and strategic planning "
            "while maintaining the mission control aesthetic and operational excellence."
        )
        
        if context:
            return f"{base_context}\nCurrent context: {context}"
        
        return base_context
    
    def is_available(self) -> bool:
        """Check if Google AI service is available."""
        return self.client is not None

# Global instance
google_ai_service = GoogleAIService()
