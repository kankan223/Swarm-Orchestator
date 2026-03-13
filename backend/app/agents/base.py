"""Agent base infrastructure."""
import asyncio
import functools
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional
from uuid import UUID

from app.core.redis import publish_log
from app.db.session import AsyncSessionLocal
from app.models.agent_log import AgentLog, LogLevel


@dataclass
class AgentIdentity:
    """Agent identity and configuration."""
    name: str
    agent_id: str
    purpose: str
    tools: list[str]
    memory_access: list[str]
    trigger_conditions: list[str]
    outputs: list[str]
    requires_approval: bool


def agent_node(identity: AgentIdentity):
    """Decorator for agent functions with standardized logging and error handling."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(state: Dict[str, Any], *args, **kwargs):
            event_id = state.get("event_id")
            agent_name = identity.agent_id
            
            # Start timing
            start_time = time.time()
            
            # Update agent status to running
            if "agent_status" not in state:
                state["agent_status"] = {}
            state["agent_status"][agent_name] = "running"
            
            await emit_log(
                event_id=event_id,
                agent_name=agent_name,
                action="start",
                message=f"Starting {identity.name}",
                level="info"
            )
            
            try:
                # Execute agent function
                result = await func(state, *args, **kwargs)
                
                # Update status to completed
                state["agent_status"][agent_name] = "completed"
                
                duration = int((time.time() - start_time) * 1000)
                
                await emit_log(
                    event_id=event_id,
                    agent_name=agent_name,
                    action="completed",
                    message=f"Completed {identity.name}",
                    level="success",
                    duration_ms=duration
                )
                
                return result
                
            except Exception as e:
                # Update status to error
                state["agent_status"][agent_name] = "error"
                
                duration = int((time.time() - start_time) * 1000)
                
                await emit_log(
                    event_id=event_id,
                    agent_name=agent_name,
                    action="error",
                    message=f"Error in {identity.name}: {str(e)}",
                    level="error",
                    duration_ms=duration,
                    meta_data={"error_type": type(e).__name__}
                )
                
                # Re-raise for LangGraph error handling
                raise
                
        return wrapper
    return decorator


async def emit_log(
    event_id: Optional[UUID],
    agent_name: str,
    action: str,
    message: Optional[str] = None,
    level: str = "info",
    duration_ms: Optional[int] = None,
    meta_data: Optional[Dict[str, Any]] = None
):
    """Emit log to both database and Redis Pub/Sub."""
    if not event_id:
        return
        
    # Log to database
    async with AsyncSessionLocal() as db:
        log_entry = AgentLog(
            event_id=event_id,
            agent_name=agent_name,
            action=action,
            level=LogLevel(level),
            message=message,
            duration_ms=duration_ms,
            meta_data=meta_data
        )
        db.add(log_entry)
        await db.commit()
    
    # Publish to Redis for WebSocket streaming
    from app.api.websocket import publish_agent_log
    publish_agent_log(
        event_id=str(event_id),
        agent_name=agent_name,
        action=action,
        message=message or "",
        level=level,
        duration_ms=duration_ms
    )


class LLMClient:
    """Base LLM client with retry logic."""
    
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
    
    async def call_llm(self, prompt: str, max_tokens: int = 2000) -> str:
        """Call LLM with retry logic."""
        import json
        from openai import AsyncOpenAI
        from app.core.config import settings
        
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
        for attempt in range(self.max_retries):
            try:
                response = await client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "system", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=0.1
                )
                
                content = response.choices[0].message.content
                
                # Validate JSON if it looks like JSON
                if content.strip().startswith('{'):
                    try:
                        json.loads(content)
                        return content
                    except json.JSONDecodeError:
                        if attempt == self.max_retries - 1:
                            # Final attempt failed, return as-is
                            return content
                        # Try again with stricter instructions
                        continue
                
                return content
                
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise Exception("Failed to get LLM response after retries")


# Registry of all agents
AGENT_REGISTRY: Dict[str, AgentIdentity] = {}


def register_agent(identity: AgentIdentity):
    """Register an agent identity."""
    AGENT_REGISTRY[identity.agent_id] = identity


def get_agent(agent_id: str) -> Optional[AgentIdentity]:
    """Get agent identity by ID."""
    return AGENT_REGISTRY.get(agent_id)
