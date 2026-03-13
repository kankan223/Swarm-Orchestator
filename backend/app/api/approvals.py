"""Approvals API endpoints."""
from typing import List
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.approval import Approval, ApprovalStatus
from app.models.event import Event
from app.schemas.approval import ApprovalCreate, ApprovalResponse, ApprovalDecision

router = APIRouter()


@router.get("/{event_id}/approvals", response_model=List[ApprovalResponse])
async def list_approvals(
    event_id: UUID,
    status: str = None,
    db: AsyncSession = Depends(get_db)
):
    """List pending approvals for an event."""
    # Verify event exists
    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    query = select(Approval).where(Approval.event_id == event_id)
    
    if status:
        query = query.where(Approval.status == status)
    
    result = await db.execute(query)
    approvals = result.scalars().all()
    return approvals


@router.post("/{event_id}/approvals", response_model=ApprovalResponse, status_code=status.HTTP_201_CREATED)
async def create_approval(
    event_id: UUID,
    approval: ApprovalCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new approval request (used by agents)."""
    event_result = await db.execute(select(Event).where(Event.id == event_id))
    event = event_result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db_approval = Approval(
        event_id=event_id,
        approval_type=approval.approval_type,
        title=approval.title,
        description=approval.description,
        payload=approval.payload,
        requested_by=approval.requested_by,
        expires_at=approval.expires_at,
        status=ApprovalStatus.PENDING,
    )
    db.add(db_approval)
    await db.commit()
    await db.refresh(db_approval)
    return db_approval


@router.get("/{event_id}/approvals/{approval_id}", response_model=ApprovalResponse)
async def get_approval(
    event_id: UUID,
    approval_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get approval details."""
    result = await db.execute(
        select(Approval)
        .where(Approval.id == approval_id, Approval.event_id == event_id)
    )
    approval = result.scalar_one_or_none()
    
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    
    return approval


@router.post("/{event_id}/approvals/{approval_id}/approve", response_model=ApprovalResponse)
async def approve_action(
    event_id: UUID,
    approval_id: UUID,
    decision: ApprovalDecision,
    db: AsyncSession = Depends(get_db)
):
    """Approve or reject an action."""
    result = await db.execute(
        select(Approval)
        .where(Approval.id == approval_id, Approval.event_id == event_id)
    )
    approval = result.scalar_one_or_none()
    
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    
    if approval.status != ApprovalStatus.PENDING:
        raise HTTPException(status_code=400, detail="Approval already processed")
    
    if decision.approved:
        approval.status = ApprovalStatus.APPROVED
    else:
        approval.status = ApprovalStatus.REJECTED
    
    approval.approved_by = "organizer"  # Would come from auth
    approval.approved_at = datetime.utcnow()
    
    # Add reason to metadata if rejected
    if not decision.approved and decision.reason:
        approval.meta_data = {"rejection_reason": decision.reason}
    
    await db.commit()
    await db.refresh(approval)
    return approval


@router.post("/{event_id}/approvals/{approval_id}/reject", response_model=ApprovalResponse)
async def reject_action(
    event_id: UUID,
    approval_id: UUID,
    decision: ApprovalDecision,
    db: AsyncSession = Depends(get_db)
):
    """Reject an action (convenience endpoint)."""
    return await approve_action(event_id, approval_id, decision, db)
