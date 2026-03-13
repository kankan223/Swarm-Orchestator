"""
ELS Security Fortress - Authentication & Validation Layer
Implements JWT auth, rate limiting, and input sanitization
"""

from fastapi import HTTPException, Security, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from pydantic import BaseModel, validator, EmailStr
from typing import Optional, List, Dict, Any
import re
import uuid
import jwt
from datetime import datetime, timedelta
import hashlib
import logging
from functools import wraps

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Rate limiting setup
limiter = Limiter(key_func=get_remote_address)
app = None  # Will be set by main.py

# JWT Configuration
JWT_SECRET_KEY = "els-super-secret-jwt-key-change-in-production"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Security patterns
EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
DANGEROUS_PATTERNS = [
    r'<script[^>]*>.*?</script>',  # Script tags
    r'javascript:',               # JavaScript protocol
    r'on\w+\s*=',                 # Event handlers
    r'eval\s*\(',                 # Eval functions
    r'document\.',                # Document access
    r'window\.',                  # Window access
]

class SecurityConfig:
    """Security configuration for ELS"""
    
    # Rate limits
    SWARM_START_LIMIT = "1/10seconds"  # 1 swarm start per 10 seconds
    API_REQUEST_LIMIT = "100/minute"   # 100 API requests per minute
    WEBSOCKET_LIMIT = "1000/hour"      # 1000 WebSocket messages per hour
    
    # JWT settings
    SECRET_KEY = JWT_SECRET_KEY
    ALGORITHM = JWT_ALGORITHM
    EXPIRATION_HOURS = JWT_EXPIRATION_HOURS
    
    # Input validation
    MAX_EMAIL_LENGTH = 255
    MAX_NAME_LENGTH = 100
    MAX_TEXT_LENGTH = 10000
    MAX_FILE_SIZE_MB = 10

class TokenData(BaseModel):
    """JWT token data structure"""
    user_id: str
    email: str
    role: str
    exp: Optional[datetime] = None

class SecureUser(BaseModel):
    """Secure user model for authentication"""
    id: str
    email: EmailStr
    role: str = "organizer"
    is_active: bool = True

class SecureCSVUpload(BaseModel):
    """Secure CSV upload model"""
    event_id: str
    file_content: str
    
    @validator('file_content')
    def validate_csv_content(cls, v):
        """Validate and sanitize CSV content"""
        if not v:
            raise ValueError("CSV content cannot be empty")
        
        # Check file size (approximate)
        if len(v.encode('utf-8')) > SecurityConfig.MAX_FILE_SIZE_MB * 1024 * 1024:
            raise ValueError(f"File too large. Max size: {SecurityConfig.MAX_FILE_SIZE_MB}MB")
        
        # Sanitize dangerous patterns
        sanitized = sanitize_input(v)
        
        # Basic CSV validation
        lines = sanitized.strip().split('\n')
        if len(lines) < 2:
            raise ValueError("CSV must have at least a header and one data row")
        
        # Validate header (must contain required columns)
        header = lines[0].lower()
        required_columns = ['name', 'email', 'role']
        for col in required_columns:
            if col not in header:
                raise ValueError(f"CSV must contain '{col}' column")
        
        return sanitized

class SecureParticipantData(BaseModel):
    """Secure participant data model"""
    name: str
    email: EmailStr
    role: str
    
    @validator('name')
    def validate_name(cls, v):
        """Validate and sanitize name"""
        if not v or not v.strip():
            raise ValueError("Name cannot be empty")
        
        # Remove dangerous characters
        sanitized = sanitize_input(v.strip())
        
        if len(sanitized) > SecurityConfig.MAX_NAME_LENGTH:
            raise ValueError(f"Name too long. Max: {SecurityConfig.MAX_NAME_LENGTH} characters")
        
        return sanitized
    
    @validator('email')
    def validate_email(cls, v):
        """Validate email format"""
        if not EMAIL_PATTERN.match(v):
            raise ValueError("Invalid email format")
        
        if len(v) > SecurityConfig.MAX_EMAIL_LENGTH:
            raise ValueError(f"Email too long. Max: {SecurityConfig.MAX_EMAIL_LENGTH} characters")
        
        return v.lower()
    
    @validator('role')
    def validate_role(cls, v):
        """Validate role"""
        valid_roles = ['attendee', 'speaker', 'volunteer', 'vip', 'student', 'press']
        if v.lower() not in valid_roles:
            raise ValueError(f"Role must be one of: {', '.join(valid_roles)}")
        
        return v.lower()

def sanitize_input(input_str: str) -> str:
    """Sanitize input string to prevent injection attacks"""
    if not input_str:
        return ""
    
    # Remove dangerous patterns
    sanitized = input_str
    for pattern in DANGEROUS_PATTERNS:
        sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE | re.DOTALL)
    
    # Remove control characters except newlines and tabs
    sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', sanitized)
    
    # Normalize whitespace
    sanitized = ' '.join(sanitized.split())
    
    return sanitized.strip()

def create_jwt_token(user: SecureUser) -> str:
    """Create JWT token for user"""
    payload = {
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=SecurityConfig.EXPIRATION_HOURS),
        "iat": datetime.utcnow()
    }
    
    return jwt.encode(payload, SecurityConfig.SECRET_KEY, algorithm=SecurityConfig.ALGORITHM)

def verify_jwt_token(credentials: HTTPAuthorizationCredentials = Security(HTTPBearer())) -> TokenData:
    """Verify JWT token and return token data"""
    try:
        payload = jwt.decode(
            credentials.credentials, 
            SecurityConfig.SECRET_KEY, 
            algorithms=[SecurityConfig.ALGORITHM]
        )
        
        # Check expiration
        if datetime.utcnow() > datetime.fromtimestamp(payload['exp']):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired"
            )
        
        return TokenData(**payload)
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

def require_organizer(current_user: TokenData = Depends(verify_jwt_token)):
    """Require organizer role for sensitive operations"""
    if current_user.role != "organizer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organizer role required"
        )
    return current_user

def rate_limit_swarm_start():
    """Rate limit decorator for swarm start endpoint"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This will be handled by SlowAPI middleware
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def setup_security_middleware(fastapi_app):
    """Setup all security middleware for FastAPI app"""
    global app
    app = fastapi_app
    
    # Add CORS middleware
    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )
    
    # Add rate limiting middleware
    fastapi_app.state.limiter = limiter
    fastapi_app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    fastapi_app.add_middleware(SlowAPIMiddleware)
    
    logger.info("Security fortress initialized")

class SecurityValidator:
    """Centralized security validation"""
    
    @staticmethod
    def validate_participant_batch(participants: List[Dict[str, Any]]) -> List[SecureParticipantData]:
        """Validate batch of participant data"""
        validated_participants = []
        errors = []
        
        for i, participant in enumerate(participants):
            try:
                validated = SecureParticipantData(**participant)
                validated_participants.append(validated)
            except Exception as e:
                errors.append(f"Row {i+1}: {str(e)}")
        
        if errors and len(errors) > len(participants) * 0.1:  # More than 10% errors
            raise ValueError(f"Too many validation errors: {'; '.join(errors[:5])}")
        
        return validated_participants
    
    @staticmethod
    def validate_swarm_config(config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate swarm configuration"""
        if not isinstance(config, dict):
            raise ValueError("Swarm config must be a dictionary")
        
        # Sanitize config values
        sanitized_config = {}
        for key, value in config.items():
            if isinstance(value, str):
                sanitized_config[key] = sanitize_input(value)
            elif isinstance(value, (list, dict)):
                # Recursively sanitize nested structures
                sanitized_config[key] = SecurityValidator._sanitize_recursive(value)
            else:
                sanitized_config[key] = value
        
        return sanitized_config
    
    @staticmethod
    def _sanitize_recursive(obj):
        """Recursively sanitize nested objects"""
        if isinstance(obj, str):
            return sanitize_input(obj)
        elif isinstance(obj, list):
            return [SecurityValidator._sanitize_recursive(item) for item in obj]
        elif isinstance(obj, dict):
            return {key: SecurityValidator._sanitize_recursive(value) for key, value in obj.items()}
        else:
            return obj

# Security decorators
def secure_endpoint(func):
    """Decorator to mark endpoints as secure"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # Log security event
        logger.info(f"Secure endpoint accessed: {func.__name__}")
        return await func(*args, **kwargs)
    return wrapper

def log_security_event(event_type: str, details: Dict[str, Any]):
    """Log security events"""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "event_type": event_type,
        "details": details
    }
    logger.info(f"Security Event: {log_entry}")

# Example usage in endpoints:
# @router.post("/api/swarm/{event_id}/start")
# @limiter.limit(SecurityConfig.SWARM_START_LIMIT)
# @rate_limit_swarm_start()
# async def start_swarm(
#     request: Request,
#     event_id: str,
#     swarm_config: SwarmStartRequest,
#     current_user: TokenData = Depends(require_organizer)
# ):
#     # Endpoint implementation
