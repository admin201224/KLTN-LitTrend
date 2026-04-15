import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from backend.main import app

client = TestClient(app)

@pytest.fixture
def mock_run_store():
    with patch("backend.app.services.run_store.create_run", new_callable=AsyncMock) as m1, \
         patch("backend.app.services.run_store.update_run_status", new_callable=AsyncMock) as m2, \
         patch("backend.app.services.run_store.init_db", new_callable=AsyncMock) as m3:
        yield m1, m2, m3

@pytest.fixture
def mock_graph():
    with patch("backend.app.api.routes.analysis.graph.ainvoke", new_callable=AsyncMock) as m:
        m.return_value = {"status": "ok"}
        yield m

def test_health_qdrant():
    with patch("backend.app.api.routes.health.QdrantClient") as mock_qdrant:
        mock_qdrant.return_value.get_collections.return_value = []
        response = client.get("/api/v1/health/qdrant")
        assert response.status_code == 200
        assert response.json() == {"status": "connected"}

def test_analyze_endpoint(mock_run_store, mock_graph):
    response = client.post("/api/v1/analyze", json={"url": "https://example.com/novel"})
    assert response.status_code == 202
    assert "run_id" in response.json()
    assert "thread_id" in response.json()

@pytest.mark.asyncio
async def test_websocket_registration():
    # FastAPI TestClient doesn't support WebSocket well with async context managers 
    # and background tasks in the same process usually, but we can test the registration logic.
    with patch("backend.app.api.routes.analysis.broadcaster.register") as mock_reg, \
         patch("backend.app.api.routes.analysis.broadcaster.unregister") as mock_unreg:
        
        # TestClient.websocket_connect is a context manager
        with client.websocket_connect("/api/v1/ws/test-thread") as websocket:
            mock_reg.assert_called_once()
            # Closing the context manager triggers disconnect
        
        mock_unreg.assert_called_once()
