import aiosqlite
import os
import json
from datetime import datetime, timezone
from pathlib import Path
from backend.app.core.config import get_settings

def _get_db():
    settings = get_settings()
    db_path = Path(settings.DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return aiosqlite.connect(db_path)

async def init_db():
    """Initialize the SQLite database with required tables and handle migrations."""
    async with _get_db() as db:
        # Create tables
        await db.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY,
                thread_id TEXT,
                input_url TEXT NOT NULL,
                input_hash TEXT NOT NULL,
                temperature REAL NOT NULL,
                top_p REAL NOT NULL,
                prompt_version TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'running',
                created_at TEXT NOT NULL,
                parent_run_id TEXT,
                result_json TEXT
            )
        """)
        
        # Check if thread_id column exists (migration)
        async with db.execute("PRAGMA table_info(runs)") as cursor:
            columns = [row[1] for row in await cursor.fetchall()]
            if "thread_id" not in columns:
                await db.execute("ALTER TABLE runs ADD COLUMN thread_id TEXT NOT NULL DEFAULT ''")
            if "result_json" not in columns:
                await db.execute("ALTER TABLE runs ADD COLUMN result_json TEXT")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS node_token_counts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                node_name TEXT NOT NULL,
                token_count INTEGER NOT NULL,
                recorded_at TEXT NOT NULL,
                FOREIGN KEY (run_id) REFERENCES runs(run_id)
            )
        """)
        await db.commit()

async def create_run(run_id: str, thread_id: str, input_url: str, input_hash: str, llm_params: dict, parent_run_id: str = None) -> None:
    """Create a new run record before pipeline execution."""
    async with _get_db() as db:
        await db.execute(
            """
            INSERT INTO runs (run_id, thread_id, input_url, input_hash, temperature, top_p, prompt_version, created_at, parent_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                thread_id,
                input_url,
                input_hash,
                llm_params.get("temperature", 0.7),
                llm_params.get("top_p", 1.0),
                llm_params.get("prompt_version", "v1"),
                datetime.now(timezone.utc).isoformat(),
                parent_run_id
            )
        )
        await db.commit()

async def append_token_count(run_id: str, node_name: str, token_count: int) -> None:
    """Append token usage metadata for a specific node in a run."""
    async with _get_db() as db:
        await db.execute(
            """
            INSERT INTO node_token_counts (run_id, node_name, token_count, recorded_at)
            VALUES (?, ?, ?, ?)
            """,
            (run_id, node_name, token_count, datetime.now(timezone.utc).isoformat())
        )
        await db.commit()

async def get_run(run_id: str) -> dict | None:
    """Fetch a single run record by ID."""
    async with _get_db() as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)) as cursor:
            row = await cursor.fetchone()
            if not row:
                return None
            
            data = dict(row)
            if data.get("result_json"):
                data["result"] = json.loads(data["result_json"])
            return data

async def list_runs() -> list[dict]:
    """List all runs ordered by creation time."""
    async with _get_db() as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT run_id, thread_id, input_url, status, created_at FROM runs ORDER BY created_at DESC") as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

async def update_run_status(run_id: str, status: str) -> None:
    """Update the status of a run (e.g., 'done', 'error')."""
    async with _get_db() as db:
        await db.execute(
            "UPDATE runs SET status = ? WHERE run_id = ?",
            (status, run_id)
        )
        await db.commit()

async def finish_run(run_id: str, status: str, result: dict) -> None:
    """Finalize a run with its status and results."""
    async with _get_db() as db:
        await db.execute(
            "UPDATE runs SET status = ?, result_json = ? WHERE run_id = ?",
            (status, json.dumps(result), run_id)
        )
        await db.commit()
