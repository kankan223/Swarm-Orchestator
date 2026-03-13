"""API routes package."""
from fastapi import APIRouter

from app.api import events, sessions, participants, approvals, logs

api_router = APIRouter()

api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(sessions.router, prefix="/events", tags=["sessions"])
api_router.include_router(participants.router, prefix="/events", tags=["participants"])
api_router.include_router(approvals.router, prefix="/events", tags=["approvals"])
api_router.include_router(logs.router, prefix="/logs", tags=["logs"])
