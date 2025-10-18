"""
API endpoint tests.
"""
import pytest
from fastapi import status
from httpx import AsyncClient

from app.schemas.motivation import MotivationalResponse


class TestMotivationAPI:
    """Test motivation API endpoints."""
    
    async def test_get_motivation_success(self, async_client: AsyncClient, sample_name_request):
        """Test successful motivation request."""
        response = await async_client.post(
            "/api/v1/motivation/motivate",
            json=sample_name_request
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "message" in data
        assert "name" in data
        assert data["name"] == sample_name_request["name"]
        assert len(data["message"]) > 0
    
    async def test_get_motivation_invalid_name(self, async_client: AsyncClient):
        """Test motivation request with invalid name."""
        response = await async_client.post(
            "/api/v1/motivation/motivate",
            json={"name": ""}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    async def test_get_motivation_suspicious_input(self, async_client: AsyncClient):
        """Test motivation request with suspicious input."""
        response = await async_client.post(
            "/api/v1/motivation/motivate",
            json={"name": "<script>alert('xss')</script>"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    async def test_get_advanced_motivation(self, async_client: AsyncClient, sample_advanced_request):
        """Test advanced motivation request."""
        response = await async_client.post(
            "/api/v1/motivation/motivate/advanced",
            json=sample_advanced_request
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "message" in data
        assert "name" in data
        assert data["name"] == sample_advanced_request["name"]
    
    async def test_get_categories(self, async_client: AsyncClient):
        """Test get categories endpoint."""
        response = await async_client.get("/api/v1/motivation/categories")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) > 0
        assert "general" in data
    
    async def test_get_random_quote(self, async_client: AsyncClient):
        """Test random quote endpoint."""
        response = await async_client.get(
            "/api/v1/motivation/random",
            params={"name": "Test User"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "quote" in data
        assert "name" in data
        assert data["name"] == "Test User"
    
    async def test_get_stats(self, async_client: AsyncClient):
        """Test stats endpoint."""
        response = await async_client.get("/api/v1/motivation/stats")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "categories" in data
        assert "total_phrases" in data
        assert "service_version" in data


class TestHealthAPI:
    """Test health check endpoints."""
    
    async def test_health_check(self, async_client: AsyncClient):
        """Test basic health check."""
        response = await async_client.get("/api/v1/health/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["status"] == "healthy"
        assert "version" in data
        assert "timestamp" in data
    
    async def test_readiness_check(self, async_client: AsyncClient):
        """Test readiness check."""
        response = await async_client.get("/api/v1/health/ready")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "status" in data
        assert "checks" in data
    
    async def test_liveness_check(self, async_client: AsyncClient):
        """Test liveness check."""
        response = await async_client.get("/api/v1/health/live")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["status"] == "alive"
        assert "uptime" in data


class TestMetricsAPI:
    """Test metrics endpoints."""
    
    async def test_get_metrics(self, async_client: AsyncClient):
        """Test metrics endpoint."""
        response = await async_client.get("/api/v1/metrics/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "uptime_seconds" in data
        assert "request_count" in data
        assert "error_count" in data
    
    async def test_get_system_metrics(self, async_client: AsyncClient):
        """Test system metrics endpoint."""
        response = await async_client.get("/api/v1/metrics/system")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "cpu_percent" in data
        assert "memory_percent" in data
    
    async def test_get_performance_metrics(self, async_client: AsyncClient):
        """Test performance metrics endpoint."""
        response = await async_client.get("/api/v1/metrics/performance")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "response_times" in data
        assert "throughput" in data
        assert "error_rates" in data


class TestRootEndpoints:
    """Test root endpoints."""
    
    async def test_root_endpoint(self, async_client: AsyncClient):
        """Test root endpoint."""
        response = await async_client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "message" in data
        assert "version" in data
    
    async def test_api_info_endpoint(self, async_client: AsyncClient):
        """Test API info endpoint."""
        response = await async_client.get("/api")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "name" in data
        assert "version" in data
        assert "environment" in data
