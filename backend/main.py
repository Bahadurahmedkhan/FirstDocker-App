"""
Enhanced FastAPI application with enterprise-grade architecture.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import BaseAPIException
from app.middleware.error_handler import setup_error_handlers
from app.middleware.request_logger import RequestLoggingMiddleware
from app.core.monitoring import MetricsMiddleware
from app.api.v1.api import api_router

# Setup logging
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Motivational API", version=settings.app_version)
    yield
    # Shutdown
    logger.info("Shutting down Motivational API")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A high-performance motivational API with enterprise-grade features",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware)

# Add metrics middleware
app.add_middleware(MetricsMiddleware)

# Setup error handlers
setup_error_handlers(app)

# Include API routes
app.include_router(api_router)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": f"Welcome to {settings.app_name}!",
        "version": settings.app_version,
        "docs": "/docs" if settings.debug else "Documentation not available in production",
        "health": "/api/v1/health/",
        "timestamp": time.time()
    }


@app.get("/api", tags=["api"])
async def api_info():
    """API information endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "endpoints": {
            "motivation": "/api/v1/motivation/",
            "health": "/api/v1/health/",
            "docs": "/docs" if settings.debug else None
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info(
        "Starting server",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        environment=settings.environment
    )
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
