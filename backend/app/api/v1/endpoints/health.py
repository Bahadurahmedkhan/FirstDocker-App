"""
Health check and system status endpoints.
"""
import time
from datetime import datetime
from typing import Dict, Any
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from ....schemas.motivation import HealthResponse
from ....core.logging import get_logger

# Initialize router
router = APIRouter(prefix="/health", tags=["health"])

# Initialize logger
logger = get_logger(__name__)

# Track startup time for uptime calculation
_startup_time = time.time()


@router.get(
    "/",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check",
    description="Check the health status of the API service."
)
async def health_check() -> HealthResponse:
    """
    Perform a basic health check.
    
    Returns the current status of the service.
    """
    try:
        uptime = time.time() - _startup_time
        
        # Check basic dependencies (in a real app, check database, external services, etc.)
        dependencies = {
            "database": "healthy",  # Would check actual DB connection
            "cache": "healthy",     # Would check Redis/memcache
            "external_apis": "healthy"  # Would check external service health
        }
        
        health_response = HealthResponse(
            status="healthy",
            version="1.0.0",
            timestamp=datetime.utcnow(),
            uptime=uptime,
            dependencies=dependencies
        )
        
        logger.info("Health check performed", uptime=uptime)
        return health_response
        
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return HealthResponse(
            status="unhealthy",
            version="1.0.0",
            timestamp=datetime.utcnow(),
            uptime=time.time() - _startup_time,
            dependencies={"error": str(e)}
        )


@router.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness check",
    description="Check if the service is ready to accept requests."
)
async def readiness_check() -> Dict[str, Any]:
    """
    Perform a readiness check.
    
    Returns whether the service is ready to handle requests.
    """
    try:
        # In a real application, you would check:
        # - Database connections
        # - External service availability
        # - Required resources
        # - Configuration validity
        
        is_ready = True
        checks = {
            "database": "ready",
            "cache": "ready",
            "configuration": "ready"
        }
        
        if not is_ready:
            logger.warning("Service not ready", checks=checks)
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "status": "not_ready",
                    "checks": checks,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        logger.info("Readiness check passed", checks=checks)
        return {
            "status": "ready",
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Readiness check failed", error=str(e))
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get(
    "/live",
    status_code=status.HTTP_200_OK,
    summary="Liveness check",
    description="Check if the service is alive and responding."
)
async def liveness_check() -> Dict[str, Any]:
    """
    Perform a liveness check.
    
    Returns whether the service is alive and can respond to requests.
    """
    try:
        # Simple liveness check - just verify the service can respond
        logger.debug("Liveness check performed")
        return {
            "status": "alive",
            "timestamp": datetime.utcnow().isoformat(),
            "uptime": time.time() - _startup_time
        }
        
    except Exception as e:
        logger.error("Liveness check failed", error=str(e))
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_alive",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )
