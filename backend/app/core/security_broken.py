"""Enhanced security with JWT authentication and rate limiting."""
import time
import hashlib
import secrets
from typing import Optional, Dict, Any
from functools import wraps

from fastapi import HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings


# JWT Security
security = HTTPBearer(auto_error=False)


def create_access_token(data: dict, expires_delta: Optional[int] = None) -> str:
    """Create JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = time.time() + expires_delta
    else:
        expire = time.time() + 3600  # 1 hour default
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify JWT token and return payload."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        return payload
    except JWTError:
        return None


def get_current_user(credentials: HTTPAuthorizationCredentials = security) -> Optional[Dict[str, Any]]:
    """Get current user from JWT token."""
    if credentials is None:
        return None
    
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if token is expired
    if payload.get("exp", 0) < time.time():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return payload


# Rate Limiting
class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self):
        self.requests = {}
    
    def is_allowed(self, key: str, limit: int, window: int = 60) -> bool:
        """Check if request is allowed based on rate limit."""
            now = time.time()
            
            if key not in self.requests:
                self.requests[key] = []
            
            # Clean old requests outside window
            self.requests[key] = [
                req_time for req_time in self.requests[key]
                if now - req_time < window
            ]
            
            # Check if under limit
            if len(self.requests[key]) >= limit:
                return False
            
            # Add current request
            self.requests[key].append(now)
            return True


# Rate limiting decorator
def rate_limit(limit: int, window: int = 60, key_func=None):
    """Decorator for rate limiting API endpoints."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get rate limit key
            if key_func:
                rate_key = key_func(*args, **kwargs)
            else:
                rate_key = "default"
            
            # Check rate limit
            if not rate_limiter.is_allowed(rate_key, limit, window):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Max {limit} requests per {window} seconds.",
                    headers={"Retry-After": str(window)},
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# Input validation and sanitization
def sanitize_string(value: str, max_length: int = 255) -> str:
    """Sanitize string input."""
    if not value:
        return ""
    
    # Remove leading dangerous characters for CSV injection
    value = value.lstrip("=+-@")
    
    # Limit length
    if len(value) > max_length:
        value = value[:max_length]
    
    # Remove HTML tags
    import re
    value = re.sub(r'<[^>]*>', '', value)
    
    # Strip whitespace
    value = value.strip()
    
    return value


def sanitize_email(email: str) -> str:
    """Validate and sanitize email address."""
    email = sanitize_string(email.lower())
    
    # Basic email validation
    import re
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format"
        )
    
    return email


def validate_uuid(uuid_str: str) -> str:
    """Validate UUID format."""
    import uuid as uuid_lib
    
    try:
        uuid_lib.UUID(uuid_str)
        return str(uuid_lib.UUID(uuid_str))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid UUID format"
        )


# Security headers
def get_security_headers() -> Dict[str, str]:
    """Get security headers for responses."""
    return {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';"
    }


# CSRF protection (simplified)
def generate_csrf_token() -> str:
    """Generate CSRF token."""
    return secrets.token_urlsafe(32)


# Rate limiter instance
rate_limiter = RateLimiter()


# Event-based rate limiting keys
def get_event_rate_key(event_id: str) -> str:
    """Get rate limit key for event."""
    return f"event:{event_id}"


def get_user_rate_key(user_id: str) -> str:
    """Get rate limit key for user."""
    return f"user:{user_id}"


# Database connection retry
async def retry_database_operation(operation, max_retries: int = 3):
    """Retry database operation with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return await operation()
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            
            # Exponential backoff
            backoff_time = 2 ** attempt
            await asyncio.sleep(backoff_time)
    
    raise Exception("Max retries exceeded")


# SQL injection prevention
def validate_sql_query(query: str) -> str:
    """Basic SQL injection prevention."""
    # Check for dangerous patterns
    dangerous_patterns = [
        "DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "CREATE",
        "EXEC", "EXECUTE", "UNION", "SELECT", "--", "/*", "*/"
    ]
    
    query_upper = query.upper()
    for pattern in dangerous_patterns:
        if pattern in query_upper:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid query parameters"
            )
    
    return query
