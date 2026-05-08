from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from uuid import uuid4
from datetime import datetime, timezone
import logging

from backend.app.api.routes.analysis import LLMParams
from backend.app.core.broadcaster import broadcaster
from backend.app.services import run_store
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from backend.app.graph.graph import create_graph

router = APIRouter()
logger = logging.getLogger(__name__)

class ReplayRequest(BaseModel):
    checkpoint_id: str
    thread_id: str
    run_id: str # Original run_id for parent reference
    llm_params: LLMParams | None = None

@router.get("/{thread_id}")
async def list_checkpoints(thread_id: str):
    """List all LangGraph checkpoints for a given thread."""
    config = {"configurable": {"thread_id": thread_id}}
    history = []
    async with AsyncSqliteSaver.from_conn_string("data/checkpoints.db") as memory:
        local_graph = create_graph().compile(checkpointer=memory)
        async for state in local_graph.aget_state_history(config):
            node_name = "END"
            if state.next:
                node_name = state.next[0]
            elif state.metadata and 'source' in state.metadata:
                node_name = f"after_{state.metadata['source']}"

            history.append({
                "checkpoint_id": state.config["configurable"].get("checkpoint_id"),
                "thread_id": thread_id,
                "node_name": node_name,
                "created_at": state.created_at if hasattr(state, "created_at") else (f"Step {state.metadata.get('step')}" if state.metadata else None),
                "has_result": "analysis_result" in state.values and state.values["analysis_result"] is not None
            })
    return history

@router.post("/replay")
async def replay_from_checkpoint(request: ReplayRequest, background_tasks: BackgroundTasks):
    """Trigger a replay from a specific checkpoint with optional parameter override."""
    replay_run_id = str(uuid4())
    
    # Verify checkpoint exists
    config = {
        "configurable": {
            "thread_id": request.thread_id,
            "checkpoint_id": request.checkpoint_id
        }
    }
    
    async with AsyncSqliteSaver.from_conn_string("data/checkpoints.db") as memory:
        local_graph = create_graph().compile(checkpointer=memory)
        state = await local_graph.aget_state(config)
        
    if not state.values:
        raise HTTPException(status_code=404, detail={"message": "Checkpoint not found", "code": "CHECKPOINT_NOT_FOUND"})

    params = request.llm_params.model_dump() if request.llm_params else LLMParams().model_dump()
    
    # Store record of replay
    # We use the original thread_id because we want to share the same history/state
    # But new run_id for tracking this specific execution
    await run_store.create_run(
        replay_run_id, 
        request.thread_id, 
        "REPLAY", 
        "replay_hash", 
        params, 
        parent_run_id=request.run_id
    )

    background_tasks.add_task(
        run_replay, 
        request.thread_id, 
        replay_run_id, 
        request.checkpoint_id, 
        params
    )
    
    return {"replay_run_id": replay_run_id, "thread_id": request.thread_id}

async def run_replay(thread_id: str, run_id: str, checkpoint_id: str, params: dict):
    """Background task to resume graph from a checkpoint."""
    try:
        config = {
            "configurable": {
                "thread_id": thread_id,
                "checkpoint_id": checkpoint_id
            }
        }
        
        # We start by sending a start event
        await broadcaster.send_event(thread_id, {
            "type": "agent_message",
            "agent": "system",
            "content": f"Initiating replay from checkpoint: {checkpoint_id} with updated parameters...",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        # Resume execution
        # In replay, we often want to override params in the state
        # We can do this by updating the state before invoking
        async with AsyncSqliteSaver.from_conn_string("data/checkpoints.db") as memory:
            local_graph = create_graph().compile(checkpointer=memory)
            await local_graph.aupdate_state(config, {"llm_params": params})
            
            final_state = await local_graph.ainvoke(None, config=config)
        
        result_content = {
            "forecast_result": final_state.get("forecast_result"),
            "analysis_result": final_state.get("analysis_result"),
            "debate_messages": final_state.get("debate_messages"),
            "run_id": run_id,
            "sources_processed": len(final_state.get("chunks", []))
        }

        await broadcaster.send_event(thread_id, {
            "type": "pipeline_done",
            "agent": None,
            "content": result_content,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        await run_store.finish_run(run_id, "done", result_content)
        
    except Exception as e:
        logger.error(f"Replay failed: {e}")
        await broadcaster.send_event(thread_id, {
            "type": "error",
            "agent": "system",
            "content": f"Replay execution failed: {str(e)}",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        await run_store.update_run_status(run_id, "error")

