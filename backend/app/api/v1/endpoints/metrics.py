"""
Metrics and monitoring endpoints.
"""
from typing import Dict, Any
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from ....core.monitoring import metrics, HealthChecker
from ....core.logging import get_logger

# Initialize router
router = APIRouter(prefix="/metrics", tags=["metrics"])
logger = get_logger(__name__)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    summary="Get application metrics",
    description="Get comprehensive application and system metrics."
)
async def get_metrics() -> Dict[str, Any]:
    """Get application metrics."""
    try:
        metrics_data = metrics.get_metrics()
        logger.info("Metrics requested", metrics_count=len(metrics_data))
        return metrics_data
    except Exception as e:
        logger.error("Failed to get metrics", error=str(e))
        raise JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Failed to retrieve metrics"}
        )


@router.get(
    "/system",
    status_code=status.HTTP_200_OK,
    summary="Get system metrics",
    description="Get system resource utilization metrics."
)
async def get_system_metrics() -> Dict[str, Any]:
    """Get system resource metrics."""
    try:
        system_metrics = metrics.get_system_metrics()
        logger.info("System metrics requested")
        return system_metrics
    except Exception as e:
        logger.error("Failed to get system metrics", error=str(e))
        raise JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Failed to retrieve system metrics"}
        )


@router.get(
    "/health/detailed",
    status_code=status.HTTP_200_OK,
    summary="Detailed health check",
    description="Get detailed health status of all system components."
)
async def detailed_health_check() -> Dict[str, Any]:
    """Get detailed health status."""
    try:
        health_status = {
            "overall_status": "healthy",
            "timestamp": metrics.start_time,
            "checks": {
                "database": HealthChecker.check_database(),
                "external_services": HealthChecker.check_external_services(),
                "system_resources": HealthChecker.check_system_resources(),
                "application": {
                    "status": "healthy",
                    "uptime": time.time() - metrics.start_time,
                    "request_count": metrics.request_count,
                    "error_count": metrics.error_count
                }
            }
        }
        
        # Determine overall status
        for check_name, check_result in health_status["checks"].items():
            if check_result.get("status") == "unhealthy":
                health_status["overall_status"] = "unhealthy"
            elif check_result.get("status") == "degraded" and health_status["overall_status"] == "healthy":
                health_status["overall_status"] = "degraded"
        
        logger.info("Detailed health check performed", status=health_status["overall_status"])
        return health_status
        
    except Exception as e:
        logger.error("Failed to perform detailed health check", error=str(e))
        raise JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Failed to perform health check"}
        )


@router.get(
    "/performance",
    status_code=status.HTTP_200_OK,
    summary="Get performance metrics",
    description="Get application performance metrics."
)
async def get_performance_metrics() -> Dict[str, Any]:
    """Get performance metrics."""
    try:
        performance_data = {
            "response_times": {
                "count": len(metrics.response_times),
                "average": sum(metrics.response_times) / len(metrics.response_times) if metrics.response_times else 0,
                "min": min(metrics.response_times) if metrics.response_times else 0,
                "max": max(metrics.response_times) if metrics.response_times else 0,
                "p95": sorted(metrics.response_times)[int(len(metrics.response_times) * 0.95)] if metrics.response_times else 0,
                "p99": sorted(metrics.response_times)[int(len(metrics.response_times) * 0.99)] if metrics.response_times else 0
            },
            "throughput": {
                "requests_per_second": metrics.request_count / (time.time() - metrics.start_time) if time.time() > metrics.start_time else 0,
                "total_requests": metrics.request_count
            },
            "error_rates": {
                "error_count": metrics.error_count,
                "error_rate": metrics.error_count / metrics.request_count if metrics.request_count > 0 else 0
            }
        }
        
        logger.info("Performance metrics requested")
        return performance_data
        
    except Exception as e:
        logger.error("Failed to get performance metrics", error=str(e))
        raise JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Failed to retrieve performance metrics"}
        )
