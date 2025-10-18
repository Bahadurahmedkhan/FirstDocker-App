"""
API v1 router configuration.
"""
from fastapi import APIRouter

from .endpoints import motivation, health, metrics

# Create API v1 router
api_router = APIRouter(prefix="/api/v1")

# Include endpoint routers
api_router.include_router(motivation.router)
api_router.include_router(health.router)
api_router.include_router(metrics.router)
