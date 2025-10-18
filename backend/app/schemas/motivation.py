"""
Pydantic schemas for motivation-related data models.
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator


class NameRequest(BaseModel):
    """Request schema for name input."""
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="The name to generate motivation for",
        example="John Doe"
    )
    
    @validator('name')
    def validate_name(cls, v):
        """Validate and clean the name."""
        if not v or not v.strip():
            raise ValueError('Name cannot be empty')
        
        # Clean the name
        cleaned_name = v.strip()
        
        # Check for valid characters (letters, spaces, hyphens, apostrophes)
        if not all(c.isalpha() or c.isspace() or c in "-'" for c in cleaned_name):
            raise ValueError('Name contains invalid characters')
        
        return cleaned_name


class MotivationalResponse(BaseModel):
    """Response schema for motivational messages."""
    message: str = Field(
        ...,
        description="The motivational message",
        example="Never Give Up John Doe! Champ, keep going!"
    )
    name: str = Field(
        ...,
        description="The name that was provided",
        example="John Doe"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the message was generated"
    )
    message_id: str = Field(
        ...,
        description="Unique identifier for this message",
        example="msg_123456789"
    )


class MotivationalMessage(BaseModel):
    """Base motivational message schema."""
    id: str = Field(..., description="Unique message identifier")
    content: str = Field(..., description="The motivational content")
    category: str = Field(..., description="Message category")
    intensity: int = Field(
        ...,
        ge=1,
        le=10,
        description="Motivation intensity level (1-10)"
    )
    tags: List[str] = Field(default_factory=list, description="Message tags")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MotivationRequest(BaseModel):
    """Extended request schema for motivation generation."""
    name: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = Field(None, description="Preferred motivation category")
    intensity: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="Desired motivation intensity (1-10)"
    )
    include_timestamp: bool = Field(True, description="Include timestamp in response")
    include_message_id: bool = Field(True, description="Include message ID in response")


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    uptime: Optional[float] = Field(None, description="Service uptime in seconds")
    dependencies: Optional[dict] = Field(None, description="Dependency status")
