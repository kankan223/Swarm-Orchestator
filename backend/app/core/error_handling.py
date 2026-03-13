"""Enhanced error handling and edge case management."""
import asyncio
import logging
from typing import Any, Dict, Optional
from functools import wraps
from datetime import datetime, timedelta

from fastapi import HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

# Configure logging
logger = logging.getLogger(__name__)


class ErrorHandler:
    """Centralized error handling."""
    
    @staticmethod
    def database_error(error: Exception, context: str = "") -> HTTPException:
        """Handle database errors with context."""
        logger.error(f"Database error in {context}: {str(error)}")
        
        # Handle specific database errors
        error_str = str(error).lower()
        
        if "connection" in error_str or "timeout" in error_str:
            return HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database service unavailable. Please try again later.",
                code="DATABASE_UNAVAILABLE"
            )
        elif "constraint" in error_str or "duplicate" in error_str:
            return HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Data conflict. The resource already exists or violates constraints.",
                code="DATA_CONFLICT"
            )
        elif "foreign key" in error_str:
            return HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reference to related resource.",
                code="INVALID_REFERENCE"
            )
        else:
            return HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database operation failed. Please try again.",
                code="DATABASE_ERROR"
            )
    
    @staticmethod
    def validation_error(message: str, field: str = None) -> HTTPException:
        """Handle validation errors with field context."""
        logger.warning(f"Validation error: {message}")
        
        return HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=message,
            code="VALIDATION_ERROR",
            field=field
        )
    
    @staticmethod
    def authentication_error(message: str = "Authentication failed") -> HTTPException:
        """Handle authentication errors."""
        logger.warning(f"Authentication error: {message}")
        
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=message,
            code="AUTHENTICATION_ERROR"
        )
    
    @staticmethod
    def authorization_error(message: str = "Access denied") -> HTTPException:
        """Handle authorization errors."""
        logger.warning(f"Authorization error: {message}")
        
        return HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=message,
            code="AUTHORIZATION_ERROR"
        )
    
    @staticmethod
    def rate_limit_error(limit: int, window: int) -> HTTPException:
        """Handle rate limiting errors."""
        logger.warning(f"Rate limit exceeded: {limit} requests per {window} seconds")
        
        return HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {limit} requests per {window} seconds.",
            code="RATE_LIMIT_EXCEEDED"
        )
    
    @staticmethod
    def not_found_error(resource: str = "Resource") -> HTTPException:
        """Handle not found errors."""
        logger.info(f"Resource not found: {resource}")
        
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found",
            code="NOT_FOUND"
        )
    
    @staticmethod
    def internal_error(message: str = "Internal server error") -> HTTPException:
        """Handle internal server errors."""
        logger.error(f"Internal server error: {message}")
        
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal server error occurred. Please try again later.",
            code="INTERNAL_ERROR"
        )


class RetryHandler:
    """Enhanced retry logic with exponential backoff."""
    
    @staticmethod
    async def database_operation(operation, max_retries: int = 3, base_delay: float = 1.0):
        """Retry database operations with exponential backoff."""
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                return await operation()
            except Exception as e:
                last_exception = e
                if attempt == max_retries - 1:
                    logger.error(f"Database operation failed after {max_retries} attempts: {str(e)}")
                    raise e
                
                delay = base_delay * (2 ** attempt)
                logger.warning(f"Database operation attempt {attempt + 1} failed, retrying in {delay}s: {str(e)}")
                await asyncio.sleep(delay)
        
        # This should not be reached due to the raise above
        raise last_exception


class ConstraintHandler:
    """Handle database constraint violations."""
    
    @staticmethod
    def handle_duplicate_key(error: Exception, entity: str, field: str) -> HTTPException:
        """Handle duplicate key violations."""
        logger.warning(f"Duplicate {entity} with {field}: {str(error)}")
        
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{entity.capitalize()} with this {field} already exists.",
            code="DUPLICATE_KEY",
            field=field
        )
    
    @staticmethod
    def handle_foreign_key(error: Exception, entity: str, field: str) -> HTTPException:
        """Handle foreign key violations."""
        logger.warning(f"Foreign key violation in {entity}: {str(error)}")
        
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field} specified for {entity}.",
            code="INVALID_FOREIGN_KEY",
            field=field
        )
    
    @staticmethod
    def handle_check_constraint(error: Exception, constraint: str) -> HTTPException:
        """Handle check constraint violations."""
        logger.warning(f"Check constraint violation: {constraint}: {str(error)}")
        
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Data violates constraint: {constraint}",
            code="CHECK_CONSTRAINT_VIOLATION"
        )


class CircuitBreaker:
    """Circuit breaker pattern for preventing cascading failures."""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    async def call(self, operation, *args, **kwargs):
        """Execute operation with circuit breaker protection."""
        now = datetime.now()
        
        # Check if circuit should be reset
        if (self.state == "OPEN" and 
            (now - self.last_failure_time).seconds > self.timeout):
            self.state = "CLOSED"
            self.failure_count = 0
            logger.info("Circuit breaker reset to CLOSED")
        
        # Reject if circuit is OPEN
        if self.state == "OPEN":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service temporarily unavailable. Please try again later.",
                code="CIRCUIT_BREAKER_OPEN"
            )
        
        try:
            result = await operation(*args, **kwargs)
            
            # Success: reset failure count and possibly close circuit
            if self.failure_count > 0:
                self.failure_count = max(0, self.failure_count - 1)
                if self.failure_count == 0 and self.state == "HALF_OPEN":
                    self.state = "CLOSED"
                    logger.info("Circuit breaker closed after successful operation")
            
            return result
            
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = now
            
            logger.error(f"Operation failed: {str(e)}")
            
            # Open circuit after threshold
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                logger.error(f"Circuit breaker opened after {self.failure_count} failures")
            
            raise e


class RequestLogger:
    """Request logging for debugging and monitoring."""
    
    def __init__(self):
        self.logger = logging.getLogger("api_requests")
    
    def log_request(self, request: Request, response_status: int, duration_ms: int):
        """Log API request details."""
        self.logger.info(
            f"{request.method} {request.url} - {response_status} - {duration_ms}ms"
        )
    
    def log_error(self, request: Request, error: Exception, duration_ms: int):
        """Log API request error."""
        self.logger.error(
            f"{request.method} {request.url} - ERROR - {duration_ms}ms - {str(error)}"
        )


# Decorator for automatic error handling
def handle_errors(func):
    """Decorator for automatic error handling and logging."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = datetime.now()
        request = kwargs.get('request')
        
        try:
            result = await func(*args, **kwargs)
            
            # Log successful request
            if request:
                duration = (datetime.now() - start_time).total_seconds() * 1000
                RequestLogger().log_request(request, 200, int(duration))
            
            return result
            
        except HTTPException:
            # Re-raise HTTP exceptions (already properly formatted)
            if request:
                duration = (datetime.now() - start_time).total_seconds() * 1000
                RequestLogger().log_error(request, e, int(duration))
            raise
            
        except Exception as e:
            # Convert unexpected exceptions to HTTP 500
            if request:
                duration = (datetime.now() - start_time).total_seconds() * 1000
                RequestLogger().log_error(request, e, int(duration))
            
            raise ErrorHandler.internal_error(str(e))
    
    return wrapper


# Database health check with detailed status
async def check_database_health(db: AsyncSession) -> Dict[str, Any]:
    """Comprehensive database health check."""
    health_status = {
        "database": "unknown",
        "connections": 0,
        "last_check": datetime.utcnow().isoformat(),
        "issues": []
    }
    
    try:
        # Test basic connectivity
        result = await db.execute(text("SELECT 1"))
        if result:
            health_status["database"] = "healthy"
            health_status["connections"] = 1
        else:
            health_status["database"] = "unhealthy"
            health_status["issues"].append("Basic query failed")
    
    except Exception as e:
        health_status["database"] = "unhealthy"
        health_status["issues"].append(f"Connection error: {str(e)}")
    
    return health_status


# Graceful shutdown handling
class GracefulShutdown:
    """Handle graceful shutdown of services."""
    
    def __init__(self):
        self.shutdown_requested = False
        self.active_connections = 0
    
    def request_shutdown(self):
        """Request graceful shutdown."""
        self.shutdown_requested = True
        logger.info("Graceful shutdown requested")
    
    def can_continue(self) -> bool:
        """Check if operations can continue."""
        return not self.shutdown_requested
    
    def connection_opened(self):
        """Track new connection."""
        self.active_connections += 1
    
    def connection_closed(self):
        """Track connection closed."""
        self.active_connections = max(0, self.active_connections - 1)
    
    async def wait_for_shutdown(self, timeout: int = 30):
        """Wait for all connections to close."""
        import asyncio
        
        while self.active_connections > 0 and timeout > 0:
            await asyncio.sleep(1)
            timeout -= 1
        
        if self.active_connections == 0:
            logger.info("All connections closed, shutdown complete")
        else:
            logger.warning(f"Shutdown timeout with {self.active_connections} active connections")
