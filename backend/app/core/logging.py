"""
Centralized logging configuration with structured logging support.
"""
import logging
import sys
from typing import Dict, Any
from datetime import datetime
import json

from .config import settings


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add extra fields if present
        if hasattr(record, 'extra_fields'):
            log_entry.update(record.extra_fields)
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging() -> None:
    """Configure application logging."""
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Use structured formatter in production, simple formatter in development
    if settings.environment == "production":
        formatter = StructuredFormatter()
    else:
        formatter = logging.Formatter(settings.log_format)
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler for production
    if settings.environment == "production":
        file_handler = logging.FileHandler("app.log")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(StructuredFormatter())
        logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)


class LoggerMixin:
    """Mixin class to add logging capabilities to any class."""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        return get_logger(f"{self.__class__.__module__}.{self.__class__.__name__}")
    
    def log_info(self, message: str, **kwargs: Any) -> None:
        """Log info message with extra fields."""
        self.logger.info(message, extra={"extra_fields": kwargs})
    
    def log_error(self, message: str, **kwargs: Any) -> None:
        """Log error message with extra fields."""
        self.logger.error(message, extra={"extra_fields": kwargs})
    
    def log_warning(self, message: str, **kwargs: Any) -> None:
        """Log warning message with extra fields."""
        self.logger.warning(message, extra={"extra_fields": kwargs})
    
    def log_debug(self, message: str, **kwargs: Any) -> None:
        """Log debug message with extra fields."""
        self.logger.debug(message, extra={"extra_fields": kwargs})
