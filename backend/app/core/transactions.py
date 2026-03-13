"""Transaction management with proper error handling and rollback."""
from typing import Optional, Callable, Any, Dict
from functools import wraps
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import logging

logger = logging.getLogger(__name__)


class TransactionManager:
    """Enhanced transaction management with error handling."""
    
    @staticmethod
    @asynccontextmanager
    async def transaction(db: AsyncSession, rollback_on_error: bool = True):
        """Context manager for database transactions."""
        transaction = await db.begin()
        try:
            yield transaction
            await transaction.commit()
            logger.debug("Transaction committed successfully")
        except Exception as e:
            if rollback_on_error:
                await transaction.rollback()
                logger.error(f"Transaction rolled back due to error: {str(e)}")
            raise e
        finally:
            await db.close()
    
    @staticmethod
    async def execute_with_retry(
        db: AsyncSession,
        operation: Callable,
        max_retries: int = 3,
        base_delay: float = 1.0
    ) -> Any:
        """Execute operation with retry logic and transaction management."""
        import asyncio
        
        last_exception = None
        
        for attempt in range(max_retries):
            async with TransactionManager.transaction(db) as tx:
                try:
                    result = await operation(tx)
                    logger.debug(f"Operation succeeded on attempt {attempt + 1}")
                    return result
                    
                except Exception as e:
                    last_exception = e
                    if attempt == max_retries - 1:
                        logger.error(f"Operation failed after {max_retries} attempts: {str(e)}")
                        raise e
                    
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Operation attempt {attempt + 1} failed, retrying in {delay}s: {str(e)}")
                    await asyncio.sleep(delay)
        
        # This should not be reached due to the raise above
        raise last_exception


class DeadlockHandler:
    """Handle database deadlocks and concurrent access issues."""
    
    @staticmethod
    def detect_deadlock(error: Exception) -> bool:
        """Detect if error is a deadlock."""
        error_str = str(error).lower()
        deadlock_keywords = ["deadlock", "lock timeout", "could not serialize", "could not obtain lock"]
        
        return any(keyword in error_str for keyword in deadlock_keywords)
    
    @staticmethod
    def handle_deadlock(error: Exception, operation: str = "database operation") -> HTTPException:
        """Handle deadlock with appropriate response."""
        logger.error(f"Deadlock detected in {operation}: {str(error)}")
        
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Resource conflict. Please retry the operation.",
            code="DEADLOCK"
        )
    
    @staticmethod
    async def execute_with_deadlock_retry(
        db: AsyncSession,
        operation: Callable,
        max_retries: int = 3,
        delay_ms: int = 100
    ) -> Any:
        """Execute operation with deadlock detection and retry."""
        import asyncio
        
        for attempt in range(max_retries):
            async with TransactionManager.transaction(db) as tx:
                try:
                    result = await operation(tx)
                    return result
                    
                except Exception as e:
                    if DeadlockHandler.detect_deadlock(e):
                        logger.warning(f"Deadlock detected on attempt {attempt + 1}, retrying...")
                        if attempt < max_retries - 1:
                            await asyncio.sleep(delay_ms / 1000)
                            continue
                        else:
                            raise DeadlockHandler.handle_deadlock(e)
                    else:
                        logger.error(f"Non-deadlock error on attempt {attempt + 1}: {str(e)}")
                        if attempt == max_retries - 1:
                            raise e
                        await asyncio.sleep(delay_ms / 1000)
        
        raise Exception("Max retries exceeded in deadlock handler")


class ConnectionPoolManager:
    """Manage database connection pool health."""
    
    @staticmethod
    async def check_pool_health(db: AsyncSession) -> Dict[str, Any]:
        """Check connection pool health."""
        try:
            # Test connection
            await db.execute(text("SELECT 1"))
            
            # Get pool status (if available)
            pool_status = {
                "status": "healthy",
                "checked_at": "now",
                "message": "Connection pool operating normally"
            }
            
            return pool_status
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "checked_at": "now",
                "message": f"Connection pool error: {str(e)}",
                "error": str(e)
            }
    
    @staticmethod
    async def cleanup_connections(db: AsyncSession):
        """Cleanup idle connections."""
        try:
            # Close all connections in the pool
            await db.close()
            logger.info("Database connections cleaned up")
        except Exception as e:
            logger.error(f"Error cleaning up connections: {str(e)}")


# Decorator for automatic transaction management
def transactional(rollback_on_error: bool = True):
    """Decorator for automatic transaction management."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            db = kwargs.get('db')
            if not db:
                raise ValueError("Database session required for transactional operations")
            
            async with TransactionManager.transaction(db, rollback_on_error) as tx:
                # Add db session to kwargs for the operation
                kwargs['tx'] = tx
                result = await func(*args, **kwargs)
                return result
        
        return wrapper
    return decorator


# Batch operations with error handling
class BatchOperationManager:
    """Handle batch database operations with partial success handling."""
    
    @staticmethod
    async def execute_batch(
        db: AsyncSession,
        operations: list[tuple[str, dict]]
    ) -> Dict[str, Any]:
        """Execute batch operations with detailed error reporting."""
        results = {
            "total": len(operations),
            "successful": 0,
            "failed": 0,
            "errors": [],
            "details": []
        }
        
        async with TransactionManager.transaction(db) as tx:
            for operation_type, operation_data in operations:
                try:
                    if operation_type == "insert":
                        # Handle insert operation
                        await tx.execute(
                            text("INSERT INTO participants (event_id, name, email, role) VALUES (:event_id, :name, :email, :role)"),
                            operation_data
                        )
                        results["successful"] += 1
                        results["details"].append({"type": "insert", "data": operation_data})
                        
                    elif operation_type == "update":
                        # Handle update operation
                        await tx.execute(
                            text("UPDATE participants SET name = :name WHERE id = :id"),
                            operation_data
                        )
                        results["successful"] += 1
                        results["details"].append({"type": "update", "data": operation_data})
                    
                    else:
                        raise ValueError(f"Unsupported operation type: {operation_type}")
                
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append({
                        "operation": operation_type,
                        "data": operation_data,
                        "error": str(e)
                    })
                    logger.error(f"Batch operation failed: {operation_type} - {str(e)}")
        
        return results


# Row-level locking mechanism
class RowLockManager:
    """Implement row-level locking for concurrent access."""
    
    @staticmethod
    async def lock_row(
        db: AsyncSession,
        table: str,
        row_id: str,
        lock_timeout: int = 30
    ) -> bool:
        """Lock a specific row for concurrent operations."""
        try:
            # Acquire advisory lock
            result = await db.execute(
                text("SELECT pg_try_advisory_lock(:lock_key, :session_id)"),
                {
                    "lock_key": f"row_lock_{table}_{row_id}",
                    "session_id": f"batch_{datetime.now().isoformat()}"
                }
            )
            
            return bool(result[0]) if result else False
            
        except Exception as e:
            logger.error(f"Failed to acquire row lock: {str(e)}")
            return False
    
    @staticmethod
    async def release_lock(
        db: AsyncSession,
        table: str,
        row_id: str
    ) -> bool:
        """Release a specific row lock."""
        try:
            result = await db.execute(
                text("SELECT pg_advisory_unlock(:lock_key, :session_id)"),
                {
                    "lock_key": f"row_lock_{table}_{row_id}",
                    "session_id": f"batch_{datetime.now().isoformat()}"
                }
            )
            
            return bool(result[0]) if result else False
            
        except Exception as e:
            logger.error(f"Failed to release row lock: {str(e)}")
            return False


# Audit logging for database operations
class AuditLogger:
    """Audit logging for database operations."""
    
    def __init__(self):
        self.logger = logging.getLogger("database_audit")
    
    def log_operation(
        self,
        operation: str,
        table: str,
        user_id: Optional[str] = None,
        record_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        success: bool = True,
        error: Optional[str] = None
    ):
        """Log database operation for audit purposes."""
        audit_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "operation": operation,
            "table": table,
            "user_id": user_id,
            "record_id": record_id,
            "details": details,
            "success": success,
            "error": error
        }
        
        if success:
            self.logger.info(f"AUDIT: {operation} on {table} - SUCCESS - {audit_data}")
        else:
            self.logger.error(f"AUDIT: {operation} on {table} - FAILED - {audit_data}")


# Decorator for audit logging
def audit_operation(operation: str, table: str):
    """Decorator for automatic audit logging."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                
                # Log successful operation
                AuditLogger().log_operation(
                    operation=operation,
                    table=table,
                    user_id=kwargs.get('user_id'),
                    record_id=kwargs.get('record_id'),
                    details=kwargs.get('details')
                )
                
                return result
                
            except Exception as e:
                # Log failed operation
                AuditLogger().log_operation(
                    operation=operation,
                    table=table,
                    user_id=kwargs.get('user_id'),
                    record_id=kwargs.get('record_id'),
                    details=kwargs.get('details'),
                    success=False,
                    error=str(e)
                )
                raise e
        
        return wrapper
    return decorator
