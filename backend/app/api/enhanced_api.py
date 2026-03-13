"""Enhanced API endpoints with security and error handling."""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.security import get_current_user, rate_limit, get_event_rate_key, sanitize_string, sanitize_email, validate_uuid
from app.core.redis import publish_agent_log
from app.schemas.event import EventCreate, EventResponse, EventDashboard
from app.schemas.participant import ParticipantCreate, ParticipantResponse, ParticipantUploadResponse
from app.schemas.session import SessionCreate, SessionResponse
from app.schemas.approval import ApprovalItem, ApprovalDecision
from app.db.session import get_db


router = APIRouter(prefix="/api/v1", tags=["api"])


# Enhanced error responses
class APIError:
    """Standardized API error responses."""
    
    @staticmethod
    def not_found(resource: str = "Resource") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found",
            code="NOT_FOUND"
        )
    
    @staticmethod
    def bad_request(message: str, code: str = "BAD_REQUEST") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
            code=code
        )
    
    @staticmethod
    def forbidden(message: str = "Access denied") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=message,
            code="FORBIDDEN"
        )
    
    @staticmethod
    def internal_error(message: str = "Internal server error") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=message,
            code="INTERNAL_ERROR"
        )
    
    @staticmethod
    def conflict(message: str, code: str = "CONFLICT") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message,
            code=code
        )


# Enhanced Events API
@router.post("/events", response_model=EventResponse)
@rate_limit(limit=10, window=60)  # 10 events per minute
async def create_event(
    event: EventCreate,
    db: AsyncSession = Depends(get_db)
) -> EventResponse:
    """Create event with enhanced validation."""
    try:
        # Validate input
        if not event.name or len(event.name.strip()) < 3:
            raise APIError.bad_request("Event name must be at least 3 characters")
        
        if not event.start_date or not event.end_date:
            raise APIError.bad_request("Start date and end date are required")
        
        # Create event (implementation would go here)
        event_id = UUID()
        
        # Log creation
        await publish_agent_log(
            event_id=str(event_id),
            agent_name="api",
            action="event_created",
            message=f"Event '{event.name}' created",
            level="success"
        )
        
        return EventResponse(
            id=str(event_id),
            name=event.name,
            description=event.description,
            start_date=event.start_date,
            end_date=event.end_date,
            location=event.location,
            status="active"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        await publish_agent_log(
            agent_name="api",
            action="event_creation_failed",
            message=f"Failed to create event: {str(e)}",
            level="error"
        )
        raise APIError.internal_error("Failed to create event")


@router.get("/events/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    db: AsyncSession = Depends(get_db)
) -> EventResponse:
    """Get event details with validation."""
    try:
        # Validate UUID
        validated_event_id = validate_uuid(event_id)
        
        # Query event (mock implementation)
        # In real implementation, this would query the database
        
        return EventResponse(
            id=validated_event_id,
            name="TechSummit 2026",
            description="Annual technology conference",
            start_date="2026-06-15T09:00:00",
            end_date="2026-06-15T18:00:00",
            location="San Francisco Convention Center",
            status="active"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise APIError.internal_error("Failed to get event")


# Enhanced Participants API with CSV upload
@router.post("/participants/{event_id}/upload", response_model=ParticipantUploadResponse)
@rate_limit(limit=5, window=60)  # 5 uploads per minute
async def upload_participants_csv(
    event_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
) -> ParticipantUploadResponse:
    """Enhanced CSV upload with comprehensive validation."""
    try:
        # Validate event ID
        validated_event_id = validate_uuid(event_id)
        
        # Mock CSV processing (in real implementation, use file upload)
        participants = [
            {"name": "John Doe", "email": "john@example.com", "role": "attendee"},
            {"name": "Jane Smith", "email": "jane@example.com", "role": "speaker"}
        ]
        
        # Validate each participant
        valid_participants = []
        errors = []
        
        for i, participant in enumerate(participants, 1):
            try:
                # Validate email
                sanitized_email = sanitize_email(participant["email"])
                participant["email"] = sanitized_email
                
                # Validate name
                participant["name"] = sanitize_string(participant["name"], 100)
                
                valid_participants.append(participant)
                
            except Exception as e:
                errors.append({
                    "row": i,
                    "error": str(e),
                    "data": participant
                })
        
        # Log upload result
        await publish_agent_log(
            event_id=validated_event_id,
            agent_name="api",
            action="csv_upload",
            message=f"CSV upload processed: {len(valid_participants)} valid, {len(errors)} errors",
            level="info"
        )
        
        return ParticipantUploadResponse(
            total_rows=len(participants),
            valid_rows=len(valid_participants),
            error_rows=len(errors),
            errors=errors,
            message=f"Processed {len(participants)} participants"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise APIError.internal_error("Failed to process CSV upload")


# Enhanced Sessions API
@router.post("/sessions/{event_id}", response_model=SessionResponse)
@rate_limit(limit=20, window=60)  # 20 sessions per minute
async def create_session(
    event_id: str,
    session: SessionCreate,
    db: AsyncSession = Depends(get_db)
) -> SessionResponse:
    """Create session with validation."""
    try:
        # Validate event ID
        validated_event_id = validate_uuid(event_id)
        
        # Validate session data
        if not session.title or len(session.title.strip()) < 3:
            raise APIError.bad_request("Session title must be at least 3 characters")
        
        if session.duration_minutes < 15 or session.duration_minutes > 480:
            raise APIError.bad_request("Session duration must be between 15 and 480 minutes")
        
        # Create session (mock)
        session_id = UUID()
        
        await publish_agent_log(
            event_id=validated_event_id,
            agent_name="api",
            action="session_created",
            message=f"Session '{session.title}' created",
            level="success"
        )
        
        return SessionResponse(
            id=str(session_id),
            title=session.title,
            description=session.description,
            session_type=session.session_type,
            track=session.track,
            duration_minutes=session.duration_minutes,
            expected_attendance=session.expected_attendance,
            venue_id=session.venue_id,
            status="scheduled"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise APIError.internal_error("Failed to create session")


# Enhanced Approvals API
@router.get("/approvals/{event_id}", response_model=List[ApprovalItem])
async def get_approvals(
    event_id: str,
    db: AsyncSession = Depends(get_db)
) -> List[ApprovalItem]:
    """Get pending approvals with filtering."""
    try:
        validated_event_id = validate_uuid(event_id)
        
        # Mock approvals data
        approvals = [
            {
                "id": "approval_1",
                "agent_id": "email_agent",
                "action_type": "email_send",
                "payload": {"recipients": 50, "subject": "Welcome to TechSummit 2026"},
                "status": "pending",
                "created_at": "2026-06-15T10:00:00"
            }
        ]
        
        return approvals
        
    except HTTPException:
        raise
    except Exception as e:
        raise APIError.internal_error("Failed to get approvals")


@router.post("/approvals/{approval_id}", response_model=dict)
@rate_limit(limit=30, window=60)  # 30 approvals per minute
async def process_approval(
    approval_id: str,
    decision: ApprovalDecision,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Process approval decision with validation."""
    try:
        # Validate approval ID
        validate_uuid(approval_id)
        
        # Validate decision
        if decision.decision not in ["approved", "rejected"]:
            raise APIError.bad_request("Decision must be 'approved' or 'rejected'")
        
        # Log decision
        await publish_agent_log(
            agent_name="api",
            action=f"approval_{decision.decision}",
            message=f"Approval {approval_id} {decision.decision}",
            level="success" if decision.decision == "approved" else "warning"
        )
        
        return {
            "status": "processed",
            "approval_id": approval_id,
            "decision": decision.decision,
            "message": f"Approval {decision.decision} successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise APIError.internal_error("Failed to process approval")
