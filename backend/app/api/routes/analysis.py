import hashlib
import logging
from uuid import uuid4
from datetime import datetime, timezone
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl

from backend.app.core.broadcaster import broadcaster
from backend.app.services import run_store

router = APIRouter()
logger = logging.getLogger(__name__)

class LLMParams(BaseModel):
    temperature: float = 0.7
    top_p: float = 0.9
    prompt_version: str = "v1"

class AnalyzeRequest(BaseModel):
    url: HttpUrl
    llm_params: LLMParams | None = None

async def run_pipeline(thread_id: str, run_id: str, url: str, llm_params: dict):
    """Background task to execute the analysis pipeline."""
    try:
        # Give WebSocket time to connect after the 202 response
        import asyncio
        await asyncio.sleep(0.5)

        # Immediate feedback to UI
        await broadcaster.send_event(thread_id, {
            "type": "agent_message",
            "agent": "system",
            "content": "Initializing neural engine and loading state...",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        config = {"configurable": {"thread_id": thread_id}}
        initial_state = {
            "input_url": url,
            "run_id": run_id,
            "thread_id": thread_id,
            "llm_params": llm_params,
            "chunks": [],
            "debate_messages": [],
            "cycle_count": 0
        }
        
        from backend.app.graph.graph import create_graph
        from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
        
        # Open checkpointer once
        async with AsyncSqliteSaver.from_conn_string("data/checkpoints.db") as memory:
            # Recompile ONLY if needed for checkpointer
            workflow = create_graph()
            local_graph = workflow.compile(checkpointer=memory)
            
            # Execute the graph
            final_state = await local_graph.ainvoke(initial_state, config=config)
        
        result_content = {
            "forecast_result": final_state.get("forecast_result"),
            "analysis_result": final_state.get("analysis_result"),
            "debate_messages": final_state.get("debate_messages"),
            "cycle_count": final_state.get("cycle_count", 0),
            "run_id": run_id,
            "sources_processed": len(final_state.get("chunks", [])),
            "metadata": final_state.get("metadata")
        }

        # Emit completion event
        await broadcaster.send_event(thread_id, {
            "type": "pipeline_done",
            "agent": None,
            "content": result_content,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        await run_store.finish_run(run_id, "done", result_content)
        logger.info(f"Pipeline completed successfully for run: {run_id}")
        
    except Exception as e:
        logger.error(f"Pipeline failed for run {run_id}: {e}")
        await broadcaster.send_event(thread_id, {
            "type": "error",
            "agent": "system",
            "content": f"Pipeline execution failed: {str(e)}",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        await run_store.update_run_status(run_id, "error")

@router.post("/analyze")
async def analyze_url(request: AnalyzeRequest, background_tasks: BackgroundTasks):
    """Endpoint to initiate novel analysis."""
    run_id = str(uuid4())
    thread_id = str(uuid4())
    url_str = str(request.url)
    
    # Compute hash for reproducibility tracking
    input_hash = hashlib.sha256(url_str.encode()).hexdigest()[:16]
    
    params = request.llm_params.model_dump() if request.llm_params else LLMParams().model_dump()
    
    # Create run record in DB
    await run_store.create_run(run_id, thread_id, url_str, input_hash, params)
    
    # Launch background task
    background_tasks.add_task(run_pipeline, thread_id, run_id, url_str, params)
    
    return JSONResponse(
        content={
            "run_id": run_id, 
            "thread_id": thread_id
        }, 
        status_code=202
    )

@router.websocket("/ws/{thread_id}")
async def websocket_endpoint(websocket: WebSocket, thread_id: str):
    """WebSocket endpoint to stream analysis progress."""
    await websocket.accept()
    broadcaster.register(thread_id, websocket)
    
    try:
        # Keep connection open until explicitly closed by broadcaster or client
        while True:
            # We don't expect client messages, but we need to wait to detect disconnect
            await websocket.receive_text()
    except WebSocketDisconnect:
        broadcaster.unregister(thread_id)
        logger.info(f"WebSocket client disconnected: {thread_id}")
    except Exception as e:
        logger.error(f"WebSocket error for {thread_id}: {e}")
        broadcaster.unregister(thread_id)
