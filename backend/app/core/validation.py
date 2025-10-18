"""
Input validation utilities with security focus.
"""
import re
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, validator, Field

from .logging import get_logger

logger = get_logger(__name__)


class SecureNameRequest(BaseModel):
    """Secure name request with validation."""
    name: str = Field(..., min_length=1, max_length=100)
    
    @validator('name')
    def validate_name(cls, v):
        """Validate name for security and format."""
        if not v or not v.strip():
            raise ValueError('Name cannot be empty')
        
        # Clean the name
        cleaned = v.strip()
        
        # Check for valid characters only
        if not re.match(r"^[a-zA-Z\s\-']+$", cleaned):
            raise ValueError('Name contains invalid characters')
        
        # Check for suspicious patterns
        suspicious_patterns = [
            r'<script',
            r'javascript:',
            r'on\w+\s*=',
            r'data:',
            r'vbscript:',
            r'expression\s*\(',
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, cleaned, re.IGNORECASE):
                logger.warning("Suspicious input detected", input=cleaned, pattern=pattern)
                raise ValueError('Invalid input detected')
        
        return cleaned


class SecureMotivationRequest(BaseModel):
    """Secure motivation request with validation."""
    name: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=50)
    intensity: Optional[int] = Field(None, ge=1, le=10)
    
    @validator('name')
    def validate_name(cls, v):
        """Validate name securely."""
        return SecureNameRequest(name=v).name
    
    @validator('category')
    def validate_category(cls, v):
        """Validate category."""
        if v is None:
            return v
        
        allowed_categories = ['general', 'fitness', 'career', 'personal']
        if v not in allowed_categories:
            raise ValueError(f'Category must be one of: {allowed_categories}')
        
        return v


def sanitize_input(input_str: str) -> str:
    """Sanitize user input."""
    if not input_str:
        return ""
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\']', '', input_str)
    
    # Trim whitespace
    sanitized = sanitized.strip()
    
    return sanitized


def validate_file_upload(filename: str, content_type: str, size: int) -> bool:
    """Validate file upload for security."""
    # Allowed file types
    allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'text/plain']
    
    # Allowed extensions
    allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.txt']
    
    # Check content type
    if content_type not in allowed_types:
        logger.warning("Invalid file type", content_type=content_type)
        return False
    
    # Check file extension
    if not any(filename.lower().endswith(ext) for ext in allowed_extensions):
        logger.warning("Invalid file extension", filename=filename)
        return False
    
    # Check file size (1MB limit)
    max_size = 1024 * 1024
    if size > max_size:
        logger.warning("File too large", size=size, max_size=max_size)
        return False
    
    return True


def detect_sql_injection(input_str: str) -> bool:
    """Detect potential SQL injection attempts."""
    sql_patterns = [
        r'union\s+select',
        r'drop\s+table',
        r'delete\s+from',
        r'insert\s+into',
        r'update\s+set',
        r'exec\s*\(',
        r'execute\s*\(',
        r'script\s*>',
        r'<\s*script',
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, input_str, re.IGNORECASE):
            logger.warning("Potential SQL injection detected", input=input_str, pattern=pattern)
            return True
    
    return False


def detect_xss(input_str: str) -> bool:
    """Detect potential XSS attempts."""
    xss_patterns = [
        r'<script[^>]*>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe[^>]*>',
        r'<object[^>]*>',
        r'<embed[^>]*>',
        r'<link[^>]*>',
        r'<meta[^>]*>',
    ]
    
    for pattern in xss_patterns:
        if re.search(pattern, input_str, re.IGNORECASE):
            logger.warning("Potential XSS detected", input=input_str, pattern=pattern)
            return True
    
    return False
