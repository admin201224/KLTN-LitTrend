import logging
import json
from datetime import datetime, timezone
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage

from backend.app.graph.state import AnalysisState
from backend.app.graph.schemas import AnalysisResult
from backend.app.services import rag, run_store, model_router
from backend.app.core.broadcaster import broadcaster

logger = logging.getLogger(__name__)

async def analyzer_node(state: AnalysisState, config: RunnableConfig) -> dict:
    """
    Analyzer Agent Node:
    Extracts genre, sentiment, themes, and writing style from novel chunks.
    Uses SLM with structured output.
    """
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")
    
    # 1. Emit node_start event
    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "analyzer",
        "content": "Analyzing literary elements...",
        "token_count": 0,
        "model_used": "SLM"
    })
    
    try:
        # 2. Retrieve relevant context (AC AC3/Dev Note 101)
        retrieved_chunks = await rag.retrieve(
            query="genre sentiment themes writing style", 
            run_id=run_id, 
            top_k=10
        )
        context_text = "\n---\n".join(retrieved_chunks)
        
        # 3. Call SLM via model_router
        slm = model_router.get_model(model_router.TASK_EXTRACTION)
        structured_slm = slm.with_structured_output(AnalysisResult)
        
        prompt = f"""You are a literary analysis expert. Analyze the following excerpt from a novel.

Context from the novel (retrieved from knowledge base):
{context_text}

Provide a structured analysis with:
- genre: single genre label (e.g., "Fantasy", "Contemporary Romance", "Thriller")
- sentiment_scores: scores 0.0-1.0 for each of: joy, tension, melancholy, hope, fear
- themes: list of 3-7 thematic elements (short phrases)
- writing_style: one sentence describing narrative voice and style

Output as valid JSON matching the schema exactly."""

        # In a real run, response would have usage metadata
        response = await structured_slm.ainvoke([HumanMessage(content=prompt)])
        
        # 4. Token count extraction (Dev Note 97)
        token_count = 0
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            token_count = response.usage_metadata.get("total_tokens", 0)
        elif hasattr(response, "response_metadata") and "token_usage" in response.response_metadata:
            token_count = response.response_metadata["token_usage"].get("total_tokens", 0)
        
        # Extract the model name for the event
        model_name = getattr(slm, "model_name", "SLM")
        
        # 5. Low confidence detection (Dev Note 91-95)
        result: AnalysisResult = response
        if (result.genre.lower() in ["unknown", ""] or 
            len(result.themes) < 2 or 
            any(getattr(result.sentiment_scores, f) == 0.5 for f in ["joy", "tension", "melancholy", "hope", "fear"])):
            result.low_confidence = True
            
        # 6. Record token count
        await run_store.append_token_count(run_id, "analyzer", token_count)
        
        # 7. Emit node_complete event
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "analyzer",
            "content": f"Extracted genre={result.genre}, {len(result.themes)} themes",
            "model_used": model_name,
            "token_count": token_count
        })
        
        return {"analysis_result": result.model_dump()}
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Analyzer error: {error_msg}")
        await broadcaster.send_event(thread_id, {
            "type": "error",
            "agent": "analyzer",
            "content": f"Analysis Error: {error_msg}",
            "token_count": 0,
            "model_used": "SLM"
        })
        raise
