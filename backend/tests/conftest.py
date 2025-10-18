"""
Pytest configuration and fixtures.
"""
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from fastapi.testclient import TestClient
from httpx import AsyncClient

from main import app
from app.core.config import settings


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client() -> TestClient:
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def test_settings():
    """Test settings."""
    return settings


@pytest.fixture
def sample_name_request():
    """Sample name request for testing."""
    return {"name": "John Doe"}


@pytest.fixture
def sample_advanced_request():
    """Sample advanced request for testing."""
    return {
        "name": "Jane Smith",
        "category": "fitness",
        "intensity": 8,
        "include_timestamp": True,
        "include_message_id": True
    }
