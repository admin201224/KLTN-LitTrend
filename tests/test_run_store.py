import pytest
import os
from backend.app.services import run_store

@pytest.mark.asyncio
async def test_run_store_lifecycle():
    # Ensure DB is initialized for test
    await run_store.init_db()
    
    import uuid
    run_id = f"test_run_{uuid.uuid4()}"
    thread_id = f"test_thread_{uuid.uuid4()}"
    input_url = "https://example.com/novel"
    input_hash = "abc123hash"
    llm_params = {"temperature": 0.5, "top_p": 0.9, "prompt_version": "v2"}
    
    # 1. Create Run
    await run_store.create_run(run_id, thread_id, input_url, input_hash, llm_params)
    
    # 2. Get Run
    run = await run_store.get_run(run_id)
    assert run["thread_id"] == thread_id
    
    # 4. Finish Run
    result_data = {"score": 0.95, "debate": []}
    await run_store.finish_run(run_id, "done", result_data)
    run = await run_store.get_run(run_id)
    assert run["status"] == "done"
    assert run["result"]["score"] == 0.95
    
    # 5. List Runs
    runs = await run_store.list_runs()
    assert len(runs) >= 1
    assert runs[0]["run_id"] == run_id
    assert "thread_id" in runs[0]
