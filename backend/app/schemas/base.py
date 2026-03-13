"""Base Pydantic schemas."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


class BaseResponseSchema(BaseSchema):
    """Base response schema with ID and timestamps."""
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
