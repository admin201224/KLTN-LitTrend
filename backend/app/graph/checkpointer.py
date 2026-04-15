import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from backend.app.core.config import get_settings
from pathlib import Path

def get_checkpointer():
    """Initializes and returns a persistent SqliteSaver checkpointer."""
    settings = get_settings()
    # Checkpoint DB is separate from Runs DB as per ARCH specs
    db_path = Path("data/checkpoints.db")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Use connection pool for threading safety in FastAPI if needed
    # For now, a simple connection is fine for SqliteSaver
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    return SqliteSaver(conn)
