"""Configuration and environment variable validation."""
import os
from typing import List, Optional
from dotenv import load_dotenv

# Load .env file from parent directory
import os
from pathlib import Path
parent_dir = Path(__file__).parent.parent.parent
load_dotenv(parent_dir / ".env")

class Settings:
    """Application settings loaded from environment variables."""
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://els_user:els_password@localhost:5432/els_db")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    CHROMA_URL: str = os.getenv("CHROMA_URL", "http://localhost:8001")
    
    # API Keys
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    RESEND_API_KEY: Optional[str] = os.getenv("RESEND_API_KEY")
    
    # Security
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret-change-in-production")
    CORS_ORIGINS: List[str] = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    
    # Demo/Development
    USE_DEMO_CACHE: bool = os.getenv("USE_DEMO_CACHE", "false").lower() == "true"
    EMAIL_SANDBOX_MODE: bool = os.getenv("EMAIL_SANDBOX_MODE", "true").lower() == "true"
    
    @classmethod
    def validate(cls) -> List[str]:
        """Validate required settings and return list of missing variables."""
        missing = []
        
        required = [
            ("GOOGLE_API_KEY", cls.GOOGLE_API_KEY),
            ("RESEND_API_KEY", cls.RESEND_API_KEY),
            ("JWT_SECRET", cls.JWT_SECRET),
        ]
        
        for name, value in required:
            if not value or value == f"your-{name.lower().replace('_', '-')}-here":
                missing.append(name)
        
        return missing
    
    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production environment."""
        return os.getenv("ENVIRONMENT", "development").lower() == "production"


settings = Settings()
