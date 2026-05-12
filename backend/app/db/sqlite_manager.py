import sqlite3
import os
from contextlib import contextmanager

def get_db_path():
    return os.getenv("SQLITE_DB_PATH", "data/littrend.db")

def init_db():
    """Khởi tạo các bảng cơ sở dữ liệu vật lý (Physical ERD) cho SQLite."""
    path = get_db_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with sqlite3.connect(path) as conn:
        cursor = conn.cursor()
        
        # Table analysis_sessions: Lưu thông tin định danh cuộc hội thoại.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT,
                novel_title TEXT,
                url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table agent_logs: Lưu nhật ký suy luận của từng Agent.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                agent_name TEXT,
                content TEXT,
                tokens_used INTEGER,
                FOREIGN KEY (session_id) REFERENCES analysis_sessions (session_id)
            )
        """)
        
        conn.commit()

@contextmanager
def get_db_connection():
    conn = sqlite3.connect(get_db_path())
    try:
        yield conn
    finally:
        conn.close()

# Hàm hỗ trợ lưu log
def log_agent_action(session_id: str, agent_name: str, content: str, tokens_used: int = 0):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO agent_logs (session_id, agent_name, content, tokens_used)
            VALUES (?, ?, ?, ?)
        """, (session_id, agent_name, content, tokens_used))
        conn.commit()

# Hàm tạo session mới
def create_session(session_id: str, url: str, novel_title: str = "Unknown", user_id: str = "anonymous"):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO analysis_sessions (session_id, user_id, novel_title, url)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(session_id) DO NOTHING
        """, (session_id, user_id, novel_title, url))
        conn.commit()
