import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock

from backend.main import app

client = TestClient(app)

@pytest.fixture
def mock_graph():
    with patch("backend.app.api.routes.checkpoints.graph") as m:
        # Mock aget_state to return something
        m.aget_state = AsyncMock(return_value=MagicMock(values={"foo": "bar"}))
        m.aupdate_state = AsyncMock()
        m.ainvoke = AsyncMock(return_value={"forecast_result": {}})
        yield m

@pytest.fixture
def mock_run_store():
    with patch("backend.app.api.routes.checkpoints.run_store") as m:
        m.create_run = AsyncMock()
        m.finish_run = AsyncMock()
        yield m

def test_replay_flow(mock_graph, mock_run_store):
    payload = {
        "checkpoint_id": "ch123",
        "thread_id": "th456",
        "run_id": "run789",
        "llm_params": {"temperature": 0.1}
    }
    
    response = client.post("/api/v1/checkpoints/replay", json=payload)
    assert response.status_code == 202
    assert "replay_run_id" in response.json()
    
    mock_run_store.create_run.assert_called_once()
    mock_graph.aget_state.assert_called_once()
