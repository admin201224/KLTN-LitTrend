import os
import logging
from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

def init_tracing():
    """
    Initialize LangSmith tracing by setting the necessary environment variables.
    Explicitly disables tracing when key is missing to prevent 403 log spam.
    """
    settings = get_settings()

    # Luôn tắt LangSmith nếu key không có hoặc là placeholder
    if not settings.LANGSMITH_API_KEY or settings.LANGSMITH_API_KEY.startswith("lsv2_test"):
        os.environ["LANGCHAIN_TRACING_V2"] = "false"
        os.environ.pop("LANGCHAIN_API_KEY", None)  # xóa khỏi env để LangChain không tự kết nối
        logger.info("LangSmith tracing: disabled (no valid API key)")
        return

    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
    os.environ["LANGCHAIN_API_KEY"] = settings.LANGSMITH_API_KEY
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
    logger.info(f"LangSmith tracing enabled for project: {settings.LANGCHAIN_PROJECT}")
