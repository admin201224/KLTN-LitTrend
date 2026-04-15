import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from backend.main import app

@pytest.fixture
def test_client():
    # Use TestClient with a context manager to execute lifespan events safely
    # We must patch AsyncQdrantClient at the main module where it is instantiated
    with patch("backend.main.AsyncQdrantClient") as mock_client_class:
        mock_instance = AsyncMock()
        mock_client_class.return_value = mock_instance
        
        with TestClient(app) as client:
            yield client, mock_instance

def test_qdrant_health_endpoint_success(test_client):
    client, mock_qdrant = test_client
    # the endpoint will call request.app.state.qdrant_client.get_collections()
    mock_qdrant.get_collections.return_value = {"collections": []}
    
    response = client.get("/api/v1/health/qdrant")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "connected"

def test_qdrant_health_endpoint_failure(test_client):
    client, mock_qdrant = test_client
    mock_qdrant.get_collections.side_effect = Exception("Connection refused")
    
    response = client.get("/api/v1/health/qdrant")
    assert response.status_code == 503
    data = response.json()
    assert data["detail"] == "Database connection failed"
