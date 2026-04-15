import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from backend.main import app

client = TestClient(app)

@pytest.fixture
def mock_run_store():
    with patch("backend.app.api.routes.history.run_store") as m:
        yield m

def test_list_runs(mock_run_store):
    mock_run_store.list_runs = AsyncMock(return_value=[
        {"run_id": "1", "input_url": "url1", "status": "done"},
        {"run_id": "2", "input_url": "url2", "status": "running"}
    ])
    
    response = client.get("/api/v1/runs")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["run_id"] == "1"

def test_get_run_success(mock_run_store):
    mock_run_store.get_run = AsyncMock(return_value={
        "run_id": "1",
        "input_url": "url1",
        "result": {"debate_messages": []}
    })
    
    response = client.get("/api/v1/runs/1")
    assert response.status_code == 200
    assert response.json()["run_id"] == "1"

def test_get_run_not_found(mock_run_store):
    mock_run_store.get_run = AsyncMock(return_value=None)
    
    response = client.get("/api/v1/runs/999")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "RUN_NOT_FOUND"
