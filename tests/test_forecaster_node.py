import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from langchain_core.runnables import RunnableConfig

from backend.app.agents.forecaster import forecaster_node
from backend.app.graph.schemas import AnalysisResult, SentimentScores, ForecastResult, ScenarioForecast

@pytest.fixture
def base_state():
    return {
        "run_id": "run_999",
        "thread_id": "thread_999",
        "analysis_result": {
            "genre": "Fantasy",
            "sentiment_scores": {"joy": 0.8, "tension": 0.1, "melancholy": 0.1, "hope": 0.8, "fear": 0.1},
            "themes": ["magic", "dragons"],
            "writing_style": "Epic",
            "low_confidence": False
        },
        "debate_messages": [],
        "cycle_count": 0
    }

@pytest.fixture
def mock_forecast():
    return ForecastResult(
        scenarios=[
            ScenarioForecast(label="Optimistic", revenue_potential="High", confidence=0.8, rationale="Great"),
            ScenarioForecast(label="Base", revenue_potential="Med", confidence=1.0, rationale="Okay"),
            ScenarioForecast(label="Pessimistic", revenue_potential="Low", confidence=0.5, rationale="Bad")
        ],
        findings=["Found stuff"],
        recommendations=["Do stuff"],
        ip_score=8.5,
        market_fit="Good",
        yoy_growth_estimate=10.0
    )

@pytest.mark.asyncio
async def test_forecaster_happy_path(base_state, mock_forecast):
    with patch("backend.app.services.model_router.get_model") as mock_get_model, \
         patch("backend.app.services.run_store.append_token_count", new_callable=AsyncMock), \
         patch("backend.app.core.broadcaster.broadcaster.send_event", new_callable=AsyncMock):
        
        # Synthesis model
        mock_frontier = MagicMock()
        mock_structured = AsyncMock()
        mock_frontier.with_structured_output.return_value = mock_structured
        
        mock_res = MagicMock()
        mock_res.model_dump.return_value = mock_forecast.model_dump()
        mock_res.ip_score = 8.5
        mock_res.usage_metadata = {"total_tokens": 500}
        mock_structured.ainvoke.return_value = mock_res
        
        mock_get_model.return_value = mock_frontier
        
        result = await forecaster_node(base_state, RunnableConfig())
        
        assert "forecast_result" in result
        assert result["forecast_result"]["ip_score"] == 8.5
        assert len(result["debate_messages"]) == 0 # No debate

@pytest.mark.asyncio
async def test_forecaster_debate_loop(base_state, mock_forecast):
    # Set low confidence
    base_state["analysis_result"]["low_confidence"] = True
    
    with patch("backend.app.services.model_router.get_model") as mock_get_model, \
         patch("backend.app.services.run_store.append_token_count", new_callable=AsyncMock), \
         patch("backend.app.core.broadcaster.broadcaster.send_event", new_callable=AsyncMock):
        
        # 1. Frontier LLM (synthesis + challenges)
        mock_frontier = MagicMock()
        
        # A. Structured output for final forecast
        mock_struct_frontier = AsyncMock()
        mock_res_forecast = MagicMock()
        mock_res_forecast.model_dump.return_value = mock_forecast.model_dump()
        mock_res_forecast.usage_metadata = {"total_tokens": 100}
        mock_struct_frontier.ainvoke.return_value = mock_res_forecast
        
        # B. Non-structured for challenges (Must be AsyncMock)
        mock_frontier.ainvoke = AsyncMock()
        mock_res_challenge = MagicMock()
        mock_res_challenge.content = "Challenge context"
        mock_res_challenge.usage_metadata = {"total_tokens": 50}
        mock_frontier.ainvoke.return_value = mock_res_challenge
        
        mock_frontier.with_structured_output.return_value = mock_struct_frontier
        
        # 2. SLM (for revisions)
        mock_slm = MagicMock()
        mock_struct_slm = AsyncMock()
        # Mock Analyzer always returning low confidence to force MAX_RETRIES
        revised_res = AnalysisResult(**base_state["analysis_result"])
        mock_struct_slm.ainvoke.return_value = revised_res
        mock_slm.with_structured_output.return_value = mock_struct_slm
        
        def side_effect(task):
            return mock_frontier if task == "synthesis" else mock_slm
        mock_get_model.side_effect = side_effect
        
        result = await forecaster_node(base_state, RunnableConfig())
        
        # Should have stopped after MAX_RETRIES = 3
        # Each round adds 1 forecaster message + 1 analyzer message = 2 messages per round
        # Total 6 messages
        assert len(result["debate_messages"]) == 6
        assert result["cycle_count"] == 3
        assert "forecast_result" in result
