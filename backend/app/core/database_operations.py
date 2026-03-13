"""Database operations with comprehensive error handling and retry logic."""
import asyncio
import logging
from typing import Optional, Dict, Any, List
from uuid import UUID
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select, update, delete, insert
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.error_handling import ErrorHandler, RetryHandler, DeadlockHandler
from app.core.transactions import TransactionManager, BatchOperationManager, RowLockManager, audit_operation
from app.models.event import Event
from app.models.participant import Participant
from app.models.session import Session
from app.models.venue import Venue

logger = logging.getLogger(__name__)


class DatabaseOperations:
    """Enhanced database operations with comprehensive error handling."""
    
    def __init__(self):
        self.retry_handler = RetryHandler()
        self.deadlock_handler = DeadlockHandler()
        self.batch_manager = BatchOperationManager()
        self.lock_manager = RowLockManager()
    
    async def create_event(self, db: AsyncSession, event_data: Dict[str, Any]) -> Event:
        """Create event with comprehensive error handling."""
        try:
            # Validate required fields
            required_fields = ['name', 'start_date', 'end_date']
            for field in required_fields:
                if not event_data.get(field):
                    raise ErrorHandler.validation_error(f"Missing required field: {field}", field)
            
            # Create event
            event = Event(
                name=event_data['name'],
                description=event_data.get('description', ''),
                start_date=datetime.fromisoformat(event_data['start_date']),
                end_date=datetime.fromisoformat(event_data['end_date']),
                location=event_data.get('location', ''),
                status=event_data.get('status', 'active')
            )
            
            db.add(event)
            await db.commit()
            
            logger.info(f"Created event: {event.name} ({event.id})")
            return event
            
        except Exception as e:
            logger.error(f"Failed to create event: {str(e)}")
            raise ErrorHandler.database_error(e, "event creation")
    
    async def get_event(self, db: AsyncSession, event_id: UUID) -> Optional[Event]:
        """Get event with error handling."""
        try:
            result = await db.execute(
                select(Event).where(Event.id == event_id)
            )
            event = result.scalar_one_or_none()
            
            if event:
                logger.debug(f"Retrieved event: {event.name} ({event.id})")
            else:
                logger.warning(f"Event not found: {event_id}")
            
            return event
            
        except Exception as e:
            logger.error(f"Failed to get event {event_id}: {str(e)}")
            raise ErrorHandler.database_error(e, "event retrieval")
    
    async def create_participant_batch(
        self,
        db: AsyncSession,
        participants_data: List[Dict[str, Any]],
        event_id: UUID
    ) -> Dict[str, Any]:
        """Create participants in batch with comprehensive error handling."""
        try:
            # Validate all participants first
            valid_participants = []
            errors = []
            
            for i, participant_data in enumerate(participants_data, 1):
                try:
                    # Validate email
                    if not participant_data.get('email'):
                        raise ValueError(f"Email required for participant {i}")
                    
                    # Validate name
                    if not participant_data.get('name') or len(participant_data['name'].strip()) < 2:
                        raise ValueError(f"Valid name required for participant {i}")
                    
                    # Create participant
                    participant = Participant(
                        event_id=event_id,
                        name=participant_data['name'].strip(),
                        email=participant_data['email'].lower().strip(),
                        role=participant_data.get('role', 'attendee'),
                        participant_type=participant_data.get('participant_type', 'in_person'),
                        preferences=participant_data.get('preferences', {}),
                        availability=participant_data.get('availability', {}),
                        confirmed=True
                    )
                    
                    valid_participants.append(participant)
                    
                except ValueError as e:
                    errors.append({
                        "row": i,
                        "error": str(e),
                        "data": participant_data
                    })
            
            # Batch insert with transaction
            operations = [
                ("insert", {
                    "event_id": event_id,
                    "name": valid_participant.name,
                    "email": valid_participant.email,
                    "role": valid_participant.role,
                    "participant_type": valid_participant.participant_type,
                    "preferences": valid_participant.preferences,
                    "availability": valid_participant.availability,
                    "confirmed": valid_participant.confirmed
                })
                for valid_participant in valid_participants
            ]
            
            batch_result = await self.batch_manager.execute_batch(db, operations)
            
            # Log results
            logger.info(f"Batch participant creation: {batch_result['successful']} successful, {batch_result['failed']} failed")
            
            return {
                "total": len(participants_data),
                "successful": batch_result['successful'],
                "failed": batch_result['failed'],
                "errors": batch_result['errors'],
                "batch_id": f"batch_{datetime.now().isoformat()}"
            }
            
        except Exception as e:
            logger.error(f"Batch participant creation failed: {str(e)}")
            raise ErrorHandler.database_error(e, "batch participant creation")
    
    async def create_session_with_lock(
        self,
        db: AsyncSession,
        session_data: Dict[str, Any],
        event_id: UUID
    ) -> Session:
        """Create session with row-level locking to prevent conflicts."""
        try:
            # Validate session data
            if not session_data.get('title'):
                raise ValueError("Session title is required")
            
            # Acquire lock on event to prevent concurrent session creation
            lock_acquired = await self.lock_manager.lock_row(
                db, "events", str(event_id), lock_timeout=30
            )
            
            try:
                # Create session
                session = Session(
                    event_id=event_id,
                    title=session_data['title'],
                    description=session_data.get('description', ''),
                    session_type=session_data.get('session_type', 'talk'),
                    track=session_data.get('track', ''),
                    duration_minutes=session_data.get('duration_minutes', 60),
                    expected_attendance=session_data.get('expected_attendance', 50),
                    venue_id=session_data.get('venue_id'),
                    speaker_id=session_data.get('speaker_id'),
                    meta_data=session_data.get('meta_data', {})
                )
                
                db.add(session)
                await db.commit()
                
                logger.info(f"Created session with lock: {session.title} ({session.id})")
                return session
                
            finally:
                # Always release the lock
                if lock_acquired:
                    await self.lock_manager.release_lock(db, "events", str(event_id))
                    logger.debug(f"Released lock on event {event_id}")
            
        except Exception as e:
            logger.error(f"Failed to create session with lock {event_id}: {str(e)}")
            raise ErrorHandler.database_error(e, "session creation with lock")
    
    async def update_participant_with_retry(
        self,
        db: AsyncSession,
        participant_id: UUID,
        update_data: Dict[str, Any]
    ) -> Participant:
        """Update participant with retry logic."""
        try:
            async def operation(tx):
                # Get participant
                result = await tx.execute(
                    select(Participant).where(Participant.id == participant_id)
                )
                participant = result.scalar_one()
                
                if not participant:
                    raise ValueError(f"Participant {participant_id} not found")
                
                # Update fields
                for field, value in update_data.items():
                    if hasattr(participant, field):
                        setattr(participant, field, value)
                
                await tx.commit()
                return participant
            
            return await self.retry_handler.database_operation(
                operation=operation,
                max_retries=3
            )
            
        except Exception as e:
            logger.error(f"Failed to update participant {participant_id}: {str(e)}")
            raise ErrorHandler.database_error(e, "participant update")
    
    async def get_participants_with_filters(
        self,
        db: AsyncSession,
        event_id: UUID,
        role: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Participant]:
        """Get participants with advanced filtering and pagination."""
        try:
            query = select(Participant).where(Participant.event_id == event_id)
            
            # Apply role filter
            if role:
                query = query.where(Participant.role == role)
            
            # Apply pagination
            query = query.limit(limit).offset(offset)
            
            # Execute with relationship loading
            result = await db.execute(
                query.options(selectinload(Participant.event))
            )
            
            participants = result.scalars().all()
            logger.debug(f"Retrieved {len(participants)} participants for event {event_id}")
            
            return participants
            
        except Exception as e:
            logger.error(f"Failed to get participants for event {event_id}: {str(e)}")
            raise ErrorHandler.database_error(e, "participant retrieval")
    
    async def delete_event_cascade(
        self,
        db: AsyncSession,
        event_id: UUID
    ) -> bool:
        """Delete event with cascade delete of related records."""
        try:
            # Acquire lock to prevent concurrent modifications
            lock_acquired = await self.lock_manager.lock_row(
                db, "events", str(event_id), lock_timeout=60
            )
            
            try:
                # Check if event exists
                event = await self.get_event(db, event_id)
                if not event:
                    raise ValueError(f"Event {event_id} not found")
                
                # Delete event (cascade delete should handle related records)
                await db.delete(event)
                await db.commit()
                
                logger.info(f"Deleted event and all related records: {event_id}")
                return True
                
            finally:
                if lock_acquired:
                    await self.lock_manager.release_lock(db, "events", str(event_id))
                    logger.debug(f"Released lock on event {event_id}")
            
        except Exception as e:
            logger.error(f"Failed to delete event {event_id}: {str(e)}")
            raise ErrorHandler.database_error(e, "event cascade deletion")
    
    async def execute_raw_query_with_validation(
        self,
        db: AsyncSession,
        query: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Execute raw SQL query with validation and error handling."""
        try:
            # Validate query for injection attempts
            validated_query = ErrorHandler.validate_sql_query(query)
            
            if params:
                result = await db.execute(text(validated_query), params)
            else:
                result = await db.execute(text(validated_query))
            
            logger.debug(f"Executed raw query: {query[:100]}...")
            return result
            
        except Exception as e:
            logger.error(f"Raw query execution failed: {str(e)}")
            raise ErrorHandler.database_error(e, "raw query execution")
    
    async def check_database_integrity(self, db: AsyncSession) -> Dict[str, Any]:
        """Comprehensive database integrity check."""
        integrity_status = {
            "timestamp": datetime.utcnow().isoformat(),
            "checks": {},
            "issues": [],
            "overall_status": "unknown"
        }
        
        try:
            # Check table counts
            event_count = await db.execute(text("SELECT COUNT(*) FROM events"))
            participant_count = await db.execute(text("SELECT COUNT(*) FROM participants"))
            session_count = await db.execute(text("SELECT COUNT(*) FROM sessions"))
            venue_count = await db.execute(text("SELECT COUNT(*) FROM venues"))
            
            integrity_status["checks"]["table_counts"] = {
                "events": event_count.scalar(),
                "participants": participant_count.scalar(),
                "sessions": session_count.scalar(),
                "venues": venue_count.scalar()
            }
            
            # Check for orphaned records
            orphaned_participants = await db.execute(text("""
                SELECT COUNT(*) FROM participants p 
                LEFT JOIN events e ON p.event_id = e.id 
                WHERE e.id IS NULL
            """))
            
            integrity_status["checks"]["orphaned_records"] = {
                "participants": orphaned_participants.scalar()
            }
            
            if orphaned_participants.scalar() > 0:
                integrity_status["issues"].append("Orphaned participants found")
            
            # Check for data consistency
            duplicate_emails = await db.execute(text("""
                SELECT email, COUNT(*) FROM participants 
                GROUP BY email HAVING COUNT(*) > 1
            """))
            
            integrity_status["checks"]["duplicate_emails"] = [
                {"email": row[0], "count": row[1]} 
                for row in duplicate_emails
            ]
            
            if integrity_status["checks"]["duplicate_emails"]:
                integrity_status["issues"].append("Duplicate participant emails found")
            
            # Determine overall status
            if not integrity_status["issues"]:
                integrity_status["overall_status"] = "healthy"
            else:
                integrity_status["overall_status"] = "degraded"
            
            return integrity_status
            
        except Exception as e:
            logger.error(f"Database integrity check failed: {str(e)}")
            integrity_status["overall_status"] = "error"
            integrity_status["issues"].append(f"Check failed: {str(e)}")
            
            return integrity_status


# Database connection pool monitoring
class ConnectionMonitor:
    """Monitor database connection pool health."""
    
    def __init__(self):
        self.connection_stats = {
            "active_connections": 0,
            "total_connections": 0,
            "last_check": None,
            "pool_size": getattr(settings, 'DB_POOL_SIZE', 10),
            "max_overflow": getattr(settings, 'DB_MAX_OVERFLOW', 20)
        }
    
    async def monitor_connections(self, db: AsyncSession) -> Dict[str, Any]:
        """Monitor connection pool status."""
        try:
            # Test connection
            await db.execute(text("SELECT 1"))
            
            self.connection_stats["last_check"] = datetime.utcnow().isoformat()
            self.connection_stats["active_connections"] += 1
            self.connection_stats["total_connections"] += 1
            
            return {
                "status": "healthy",
                "stats": self.connection_stats,
                "message": "Connection pool operating normally"
            }
            
        except Exception as e:
            self.connection_stats["last_check"] = datetime.utcnow().isoformat()
            
            return {
                "status": "unhealthy",
                "stats": self.connection_stats,
                "error": str(e)
            }
