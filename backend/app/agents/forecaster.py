import logging
import time
from datetime import datetime, timezone
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage

from backend.app.graph.state import AnalysisState
from backend.app.graph.schemas import AnalysisResult, ForecastResult, DebateMessage
from backend.app.services import run_store, model_router
from backend.app.core.broadcaster import broadcaster

logger = logging.getLogger(__name__)

MAX_RETRIES = 3

async def forecaster_node(state: AnalysisState, config: RunnableConfig) -> dict:
    """
    Forecaster Agent Node:
    Synthesizes commercial potential. 
    Implements Cyclic Logic debate if analysis confidence is low.
    """
    start_time = time.perf_counter()
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")
    
    # 1. Emit node_start event
    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "forecaster",
        "content": "Synthesizing market forecast...",
        "token_count": 0,
        "model_used": "frontier"
    })
    
    try:
        # Load models — honour llm_params overrides for replay support
        llm_params = state.get("llm_params") or {}
        frontier_llm = model_router.get_model_with_params(model_router.TASK_SYNTHESIS, llm_params)
        slm = model_router.get_model_with_params(model_router.TASK_EXTRACTION, llm_params)
        
        # 2. Cycle Logic Debate
        current_analysis = AnalysisResult(**state["analysis_result"])
        cycle_count = state.get("cycle_count", 0)
        new_debate_messages = []
        total_tokens = 0
        
        while current_analysis.low_confidence and cycle_count < MAX_RETRIES:
            cycle_count += 1
            logger.info(f"Starting debate round {cycle_count} for run {run_id}")
            
            # UX visual cue
            await broadcaster.send_event(thread_id, {
                "type": "agent_message",
                "agent": "forecaster",
                "content": f"Cross-checking round {cycle_count}...",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            
            # A. Forecaster Challenges (using Frontier LLM)
            challenge_prompt = f"""You are reviewing a literary analysis for accuracy. The following analysis has low confidence:
{current_analysis.model_dump_json()}

Identify specific uncertainties or contradictions. What aspects need re-examination?
Be specific and actionable."""
            
            challenge_response = await frontier_llm.ainvoke([HumanMessage(content=challenge_prompt)])
            challenge_content = challenge_response.content
            
            # Extract tokens
            if hasattr(challenge_response, "usage_metadata") and challenge_response.usage_metadata:
                total_tokens += challenge_response.usage_metadata.get("total_tokens", 0)
                
            new_debate_messages.append(DebateMessage(
                agent="forecaster",
                content=challenge_content,
                timestamp=datetime.now(timezone.utc).isoformat(),
                round=cycle_count
            ).model_dump())
            
            # B. Analyzer REVISES (using SLM)
            revision_prompt = f"""You are a literary analysis expert. You previously provided an analysis that was challenged.
Current Analysis:
{current_analysis.model_dump_json()}

Challenge received:
{challenge_content}

Please provide a revised, structured analysis that addresses these points. 
Ensure the output matches the required JSON schema exactly."""

            structured_slm = slm.with_structured_output(AnalysisResult)
            revised_analysis = await structured_slm.ainvoke([HumanMessage(content=revision_prompt)])
            
            # Extract tokens from SLM too
            if hasattr(revised_analysis, "usage_metadata") and revised_analysis.usage_metadata:
                total_tokens += revised_analysis.usage_metadata.get("total_tokens", 0)
            
            new_debate_messages.append(DebateMessage(
                agent="analyzer",
                content=f"Revised analysis: Genre={revised_analysis.genre}, Confidence improved? {not revised_analysis.low_confidence}",
                timestamp=datetime.now(timezone.utc).isoformat(),
                round=cycle_count
            ).model_dump())
            
            current_analysis = revised_analysis
            
            # Break early if confidence improved
            if not current_analysis.low_confidence:
                logger.info(f"Debate resolved early in round {cycle_count}")
                break
                
        # 3. Final Synthesis (using Frontier LLM)
        forecast_prompt = f"""You are a literary market analyst. Based on the following literary analysis, produce a commercial potential forecast.

Analysis:
Genre: {current_analysis.genre}
Themes: {current_analysis.themes}
Sentiment Profile: {current_analysis.sentiment_scores.model_dump_json()}
Writing Style: {current_analysis.writing_style}

Provide three scenarios (Optimistic, Base, Pessimistic) with revenue potential, confidence score (0-1), and rationale.
Also provide: 3-5 key findings, 3-5 strategic recommendations, an IP score (0-10), market fit assessment, and YoY growth estimate (%)."""

        structured_frontier = frontier_llm.with_structured_output(ForecastResult)
        forecast_response = await structured_frontier.ainvoke([HumanMessage(content=forecast_prompt)])
        
        # Final tokens
        if hasattr(forecast_response, "usage_metadata") and forecast_response.usage_metadata:
            total_tokens += forecast_response.usage_metadata.get("total_tokens", 0)
            
        # 4. Record elapsed time and tokens
        elapsed_time = time.perf_counter() - start_time
        await run_store.append_token_count(run_id, "forecaster", total_tokens)
        
        if elapsed_time > 300:
             logger.warning(f"Pipeline took {elapsed_time:.2f}s (NFR1 target: 300s)")
             
        # 5. Emit node_complete event
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "forecaster",
            "content": f"Forecast generated (Score: {forecast_response.ip_score}/10)",
            "model_used": "frontier",
            "token_count": total_tokens
        })
        
        return {
            "forecast_result": forecast_response.model_dump(),
            "debate_messages": new_debate_messages,
            "cycle_count": cycle_count,
            "analysis_result": current_analysis.model_dump() # Update analysis result if it was revised
        }
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Forecaster error: {error_msg}")
        await broadcaster.send_event(thread_id, {
            "type": "error",
            "agent": "forecaster",
            "content": f"Forecast/Debate Error: {error_msg}",
            "token_count": 0,
            "model_used": "frontier"
        })
        raise
