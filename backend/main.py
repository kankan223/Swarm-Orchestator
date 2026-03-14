"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.services.google_ai import google_ai_service
from app.services.scheduler import scheduler_service
from app.db.session import engine
from app.api import api_router
from app.api.websocket import router as ws_router
from app.api import swarm_orchestrator
from app.api import health as health_router

app = FastAPI(
    title="Event Logistics Swarm API",
    version="2.0",
    description="Multi-agent event orchestration backend"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(swarm_orchestrator.router, prefix="/api")
app.include_router(api_router, prefix="/api")
app.include_router(ws_router, prefix="/ws")
app.include_router(health_router.router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Event Logistics Swarm API",
        "version": "2.0",
        "description": "Multi-agent event orchestration backend",
        "health": "/health",
        "docs": "/docs",
        "swarm": "/api/swarm"
    }


@app.on_event("startup")
async def startup_event():
    """Validate configuration on startup."""
    missing = settings.validate()
    if missing:
        print(f"⚠️  Missing environment variables: {', '.join(missing)}")
    else:
        print("✅ All required environment variables configured")
