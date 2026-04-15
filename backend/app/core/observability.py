import os
import logging
from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

def init_tracing():
    """
    Initialize LangSmith tracing by setting the necessary environment variables.
    Fails gracefully by logging a warning if the API key is not provided.
    """
    settings = get_settings()
    
    if not settings.LANGSMITH_API_KEY:
        logger.warning("LangSmith tracing disabled — set LANGSMITH_API_KEY to enable")
        os.environ["LANGCHAIN_TRACING_V2"] = "false"
        return
        
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
    os.environ["LANGCHAIN_API_KEY"] = settings.LANGSMITH_API_KEY
    os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
    logger.info(f"LangSmith tracing enabled for project: {settings.LANGCHAIN_PROJECT}")
