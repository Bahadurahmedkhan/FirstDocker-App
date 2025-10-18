"""
Monitoring and observability utilities for the application.
"""
import time
import psutil
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from .logging import get_logger

logger = get_logger(__name__)


class MetricsCollector:
    """Collects application metrics."""
    
    def __init__(self):
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.response_times = []
    
    def record_request(self, response_time: float, status_code: int):
        """Record a request metric."""
        self.request_count += 1
        self.response_times.append(response_time)
        
        if status_code >= 400:
            self.error_count += 1
        
        # Keep only last 1000 response times
        if len(self.response_times) > 1000:
            self.response_times = self.response_times[-1000:]
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics."""
        uptime = time.time() - self.start_time
        avg_response_time = sum(self.response_times) / len(self.response_times) if self.response_times else 0
        
        return {
            "uptime_seconds": uptime,
            "request_count": self.request_count,
            "error_count": self.error_count,
            "error_rate": self.error_count / self.request_count if self.request_count > 0 else 0,
            "average_response_time": avg_response_time,
            "system": self.get_system_metrics()
        }
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get system resource metrics."""
        try:
            return {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_percent": psutil.disk_usage('/').percent,
                "process_count": len(psutil.pids())
            }
        except Exception as e:
            logger.error("Failed to get system metrics", error=str(e))
            return {}


# Global metrics collector
metrics = MetricsCollector()


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware for collecting request metrics."""
    
    async def dispatch(self, request: Request, call_next):
        """Process request and collect metrics."""
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate metrics
        response_time = time.time() - start_time
        metrics.record_request(response_time, response.status_code)
        
        # Add metrics headers
        response.headers["X-Response-Time"] = str(response_time)
        response.headers["X-Request-Count"] = str(metrics.request_count)
        
        return response


class HealthChecker:
    """Health check utilities."""
    
    @staticmethod
    def check_database() -> Dict[str, Any]:
        """Check database health."""
        # In a real application, you would check actual database connection
        return {
            "status": "healthy",
            "response_time": 0.001,
            "last_check": datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def check_external_services() -> Dict[str, Any]:
        """Check external service health."""
        # In a real application, you would check actual external services
        return {
            "status": "healthy",
            "services": {
                "redis": "healthy",
                "external_api": "healthy"
            },
            "last_check": datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def check_system_resources() -> Dict[str, Any]:
        """Check system resource health."""
        try:
            cpu_percent = psutil.cpu_percent()
            memory_percent = psutil.virtual_memory().percent
            disk_percent = psutil.disk_usage('/').percent
            
            # Define thresholds
            cpu_threshold = 80
            memory_threshold = 85
            disk_threshold = 90
            
            status = "healthy"
            if cpu_percent > cpu_threshold or memory_percent > memory_threshold or disk_percent > disk_threshold:
                status = "degraded"
            
            return {
                "status": status,
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent,
                "disk_percent": disk_percent,
                "thresholds": {
                    "cpu": cpu_threshold,
                    "memory": memory_threshold,
                    "disk": disk_threshold
                },
                "last_check": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error("Failed to check system resources", error=str(e))
            return {
                "status": "unhealthy",
                "error": str(e),
                "last_check": datetime.utcnow().isoformat()
            }


class PerformanceProfiler:
    """Performance profiling utilities."""
    
    def __init__(self):
        self.profiles = {}
    
    def start_profile(self, name: str) -> str:
        """Start profiling a function or operation."""
        profile_id = f"{name}_{int(time.time() * 1000)}"
        self.profiles[profile_id] = {
            "name": name,
            "start_time": time.time(),
            "start_memory": psutil.Process().memory_info().rss
        }
        return profile_id
    
    def end_profile(self, profile_id: str) -> Dict[str, Any]:
        """End profiling and return results."""
        if profile_id not in self.profiles:
            return {}
        
        profile = self.profiles[profile_id]
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss
        
        result = {
            "name": profile["name"],
            "duration": end_time - profile["start_time"],
            "memory_delta": end_memory - profile["start_memory"],
            "start_time": profile["start_time"],
            "end_time": end_time
        }
        
        del self.profiles[profile_id]
        return result
    
    def profile_function(self, func):
        """Decorator to profile a function."""
        def wrapper(*args, **kwargs):
            profile_id = self.start_profile(func.__name__)
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                profile_result = self.end_profile(profile_id)
                logger.info("Function profiled", **profile_result)
        return wrapper


# Global profiler instance
profiler = PerformanceProfiler()
