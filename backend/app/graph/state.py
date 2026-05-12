import operator
from typing import Annotated, Any, TypedDict

class AnalysisState(TypedDict, total=False):
    """
    LangGraph state schema for the LitTrend AI analysis pipeline.
    """
    # The original URL provided by the user for analysis.
    input_url: str 
    
    # The raw content scraped from the URL.
    raw_text: str | None 
    
    # The text chunks split for chunkwise processing. Appended with operator.add.
    chunks: Annotated[list[str], operator.add] 
    
    # The structured result from the analyzer agent.
    analysis_result: dict[str, Any] | None 
    
    # The resulting prediction/forecast.
    forecast_result: dict[str, Any] | None 
    
    # A thread of messages tracking the internal debate among agents. Appended with operator.add.
    debate_messages: Annotated[list[dict[str, Any]], operator.add] 
    
    # Unique identifier for the orchestration run.
    run_id: str | None 
    
    # Identifier for the conversation/tracking thread (useful for checkpoints).
    thread_id: str | None 

    # Tracks debate iterations for circuit breaker.
    cycle_count: int    
    # Accumulated token usage metrics (e.g. {"prompt_tokens": 100, ...}).
    token_counts: dict[str, int] | None 
    
    # Confidence level for debate loop ('high' or 'low')
    confidence_level: str | None
    
    # Flag to break out of debate
    consensus_reached: bool | None
    
    # The main AI model used for the analysis (e.g., "gemini-1.5-pro").
    model_used: str | None 
    
    # Parameters used for LLM calls (e.g., temperature).
    llm_params: dict[str, Any] | None 

    # Page metadata (title, cover_image, etc.)
    metadata: dict[str, Any] | None
