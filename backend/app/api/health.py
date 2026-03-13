"""Enhanced Health Endpoint - Comprehensive system health monitoring."""
from fastapi import APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from typing import Dict, Any
import asyncio
import time

from app.core.redis import redis_client

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/")
async def health_check() -> Dict[str, Any]:
    """Comprehensive health check endpoint."""
    start_time = time.time()
    
    health_status = {
        "status": "starting",
        "timestamp": time.time(),
        "version": "2.0",
        "services": {},
        "performance": {
            "response_time_ms": None
        }
    }
    
    # Database health check
    try:
        from app.db.session import AsyncSessionLocal
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(text("SELECT 1"))
            await db.commit()
            
            health_status["services"]["database"] = {
                "status": "healthy",
                "connection": "connected"
            }
    except Exception as e:
        health_status["services"]["database"] = {
            "status": "error",
            "error": str(e)
        }
    
    # Redis health check
    try:
        if redis_client is None:
            health_status["services"]["redis"] = {
                "status": "disabled",
                "connection": "not_available"
            }
        else:
            start_time = time.time()
            redis_client.ping()
            ping_time = round((time.time() - start_time) * 1000, 2)
            
            health_status["services"]["redis"] = {
                "status": "healthy",
                "connection": "connected",
                "ping_time_ms": ping_time
            }
    except Exception as e:
        health_status["services"]["redis"] = {
            "status": "unhealthy",
            "connection": "error",
            "error": str(e)
        }
    
    # Swarm health check
    try:
        from app.api.swarm_orchestrator import active_swarm_runs
        
        active_runs = len(active_swarm_runs)
        
        health_status["services"]["swarm"] = {
            "status": "healthy",
            "active_runs": active_runs,
            "components": ["orchestrator", "background_tasks", "state_builder"]
        }
    except Exception as e:
        health_status["services"]["swarm"] = {
            "status": "unhealthy",
            "error": str(e),
            "components": []
        }
    
    # Overall status calculation
    service_statuses = [service.get("status", "error") for service in health_status["services"].values()]
    
    if all(status == "healthy" for status in service_statuses):
        health_status["status"] = "healthy"
    elif any(status == "degraded" for status in service_statuses):
        health_status["status"] = "degraded"
    else:
        health_status["status"] = "unhealthy"
    
    # Calculate response time
    health_status["performance"]["response_time_ms"] = round((time.time() - start_time) * 1000, 2)
    
    return health_status

@router.get("/ping")
async def ping() -> Dict[str, str]:
    """Simple ping endpoint for load balancers."""
    return {
        "status": "ok",
        "message": "pong"
    }
