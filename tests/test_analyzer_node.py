import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from langchain_core.runnables import RunnableConfig

from backend.app.agents.analyzer import analyzer_node
from backend.app.graph.schemas import AnalysisResult, SentimentScores

@pytest.mark.asyncio
async def test_analyzer_node_success():
    # Mock state
    state = {
        "run_id": "test_run_789",
        "thread_id": "test_thread_012",
        "chunks": ["Chunk A", "Chunk B"]
    }
    config = RunnableConfig(configurable={"thread_id": "test_thread_012"})
    
    # Mock result
    mock_result = AnalysisResult(
        genre="Fantasy",
        sentiment_scores=SentimentScores(joy=0.8, tension=0.4, melancholy=0.1, hope=0.9, fear=0.2),
        themes=["magic", "adventure"],
        writing_style="Vivid and descriptive.",
        low_confidence=False
    )
    
    # Mocking external services
    with patch("backend.app.services.rag.retrieve", new_callable=AsyncMock) as mock_retrieve, \
         patch("backend.app.services.model_router.get_model") as mock_get_model, \
         patch("backend.app.services.run_store.append_token_count", new_callable=AsyncMock) as mock_tokens, \
         patch("backend.app.core.broadcaster.broadcaster.send_event", new_callable=AsyncMock) as mock_broadcast:
        
        mock_retrieve.return_value = ["Context chunk 1"]
        
        # Mock structured LLM
        mock_slm = MagicMock()
        mock_structured = AsyncMock()
        # Mocking the call on the structured object
        # Note: .with_structured_output(AnalysisResult) returns mock_structured
        mock_slm.with_structured_output.return_value = mock_structured
        
        # Mock response which is the pydantic model directly when using with_structured_output
        # Since AnalysisResult is a frozen/strict model, we use a MagicMock for the response
        mock_response = MagicMock()
        mock_response.model_dump.return_value = mock_result.model_dump()
        mock_response.genre = mock_result.genre
        mock_response.themes = mock_result.themes
        mock_response.sentiment_scores = mock_result.sentiment_scores
        mock_response.usage_metadata = {"total_tokens": 120}
        mock_structured.ainvoke.return_value = mock_response
        
        mock_get_model.return_value = mock_slm
        
        # Execute node
        result = await analyzer_node(state, config)
        
        # Assertions
        assert result["analysis_result"]["genre"] == "Fantasy"
        assert result["analysis_result"]["low_confidence"] == False
        
        # Verify calls
        mock_retrieve.assert_called_once()
        mock_tokens.assert_called_once_with("test_run_789", "analyzer", 120)
        assert mock_broadcast.call_count == 2

@pytest.mark.asyncio
async def test_analyzer_node_low_confidence():
    state = {"run_id": "run_low", "thread_id": "t_low"}
    
    # Themes < 2 triggers low confidence
    mock_result = AnalysisResult(
        genre="Fantasy",
        sentiment_scores=SentimentScores(joy=0.5, tension=0.5, melancholy=0.5, hope=0.5, fear=0.5), # 0.5 triggers too
        themes=["magic"], # < 2 triggers
        writing_style="Style",
        low_confidence=False
    )
    
    with patch("backend.app.services.rag.retrieve", new_callable=AsyncMock) as mock_retrieve, \
         patch("backend.app.services.model_router.get_model") as mock_get_model, \
         patch("backend.app.services.run_store.append_token_count", new_callable=AsyncMock), \
         patch("backend.app.core.broadcaster.broadcaster.send_event", new_callable=AsyncMock):
        
        mock_retrieve.return_value = ["Context"]
        mock_slm = MagicMock()
        mock_structured = AsyncMock()
        mock_slm.with_structured_output.return_value = mock_structured
        mock_structured.ainvoke.return_value = mock_result
        mock_get_model.return_value = mock_slm
        
        result = await analyzer_node(state, RunnableConfig())
        
        assert result["analysis_result"]["low_confidence"] == True
