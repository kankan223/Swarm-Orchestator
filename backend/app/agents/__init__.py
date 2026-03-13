"""Agents package initialization."""
from app.agents.base import AGENT_REGISTRY, register_agent, get_agent
from app.agents.scheduler import scheduler_agent
from app.agents.email import email_agent
from app.agents.risk import risk_agent

__all__ = [
    "AGENT_REGISTRY",
    "register_agent", 
    "get_agent",
    "scheduler_agent",
    "email_agent",
    "risk_agent"
]