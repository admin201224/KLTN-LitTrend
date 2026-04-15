from fastapi import APIRouter, HTTPException
from backend.app.services import run_store

router = APIRouter()

@router.get("/runs")
async def list_history():
    """List all past analysis runs."""
    runs = await run_store.list_runs()
    return runs

@router.get("/runs/{run_id}")
async def get_run_history(run_id: str):
    """Get full details of a specific analysis run."""
    run = await run_store.get_run(run_id)
    if not run:
        raise HTTPException(
            status_code=404, 
            detail={
                "message": "Run not found",
                "code": "RUN_NOT_FOUND"
            }
        )
    return run
