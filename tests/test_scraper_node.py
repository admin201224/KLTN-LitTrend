import pytest
from unittest.mock import AsyncMock, patch
from langchain_core.runnables import RunnableConfig

from backend.app.agents.scraper import scraper_node
from backend.app.core.exceptions import RobotsDisallowedError

@pytest.mark.asyncio
async def test_scraper_node_success():
    # Mock state
    state = {
        "input_url": "https://example.com/novel",
        "run_id": "test_run_456",
        "thread_id": "test_thread_789",
        "chunks": []
    }
    config = RunnableConfig(configurable={"thread_id": "test_thread_789"})
    
    # Mocking external services
    with patch("backend.app.services.rag.ingest", new_callable=AsyncMock) as mock_ingest, \
         patch("backend.app.services.run_store.append_token_count", new_callable=AsyncMock) as mock_tokens, \
         patch("backend.app.core.broadcaster.broadcaster.send_event", new_callable=AsyncMock) as mock_broadcast:
        
        mock_ingest.return_value = {
            "raw_text": "This is a full novel text.",
            "chunks_count": 2,
            "chunks": ["Chunk 1", "Chunk 2"],
            "collection": "run_test_run_456"
        }
        
        # Execute node
        result = await scraper_node(state, config)
        
        # Assertions
        assert result["raw_text"] == "This is a full novel text."
        assert result["chunks"] == ["Chunk 1", "Chunk 2"]
        
        # Verify service calls
        mock_ingest.assert_called_once_with("https://example.com/novel", "test_run_456")
        mock_tokens.assert_called_once_with("test_run_456", "scraper", 0)
        
        # Verify broadcast events
        assert mock_broadcast.call_count == 2
        # First call: node_start
        assert mock_broadcast.call_args_list[0][0][1]["type"] == "node_start"
        # Second call: node_complete
        assert mock_broadcast.call_args_list[1][0][1]["type"] == "node_complete"
        assert "2 chunks" in mock_broadcast.call_args_list[1][0][1]["content"]

@pytest.mark.asyncio
async def test_scraper_node_robots_blocked():
    state = {"input_url": "https://blocked.com", "run_id": "run_b", "thread_id": "t_b"}
    
    with patch("backend.app.services.rag._fetch_text", new_callable=AsyncMock) as mock_fetch, \
         patch("backend.app.core.broadcaster.broadcaster.send_event", new_callable=AsyncMock) as mock_broadcast:
        
        mock_fetch.side_effect = RobotsDisallowedError("Blocked by robots.txt")
        
        with pytest.raises(RobotsDisallowedError):
            await scraper_node(state, RunnableConfig())
            
        # Verify error event was sent
        assert any(args[0][1]["type"] == "error" for args in mock_broadcast.call_args_list)
