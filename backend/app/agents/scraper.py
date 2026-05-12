import logging
from langchain_core.runnables import RunnableConfig

from backend.app.graph.state import AnalysisState
from backend.app.services import rag, run_store
from backend.app.core.broadcaster import broadcaster
from backend.app.core.exceptions import RobotsDisallowedError

logger = logging.getLogger(__name__)

async def scraper_node(state: AnalysisState, config: RunnableConfig) -> dict:
    """
    Scraper Agent Node:
    Fetches raw text from the input URL and chunks it into the RAG store.
    """
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")
    url = state.get("input_url")
    
    # 1. Emit node_start event
    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "scraper",
        "content": f"Starting scrape for {url}",
        "token_count": 0,
        "model_used": "SLM"
    })
    
    try:
        # 2. Call RAG ingestion — raw_text is returned directly, no double-fetch
        ingest_result = await rag.ingest(url, run_id)
        raw_text = ingest_result["raw_text"]
        chunks_count = ingest_result["chunks_count"]
        chunks = ingest_result["chunks"]
        
        # 2.1 Fetch Page Metadata (Title, Cover Image)
        metadata = await rag.fetch_page_metadata(url)
        await broadcaster.send_event(thread_id, {
            "type": "metadata_fetched",
            "agent": "scraper",
            "metadata": metadata
        })

        # 3. Record token count (0 for scraper as per AC/Dev Notes)
        await run_store.append_token_count(run_id, "scraper", 0)
        
        # 4. Emit node_complete event
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "scraper",
            "content": f"Scraped {chunks_count} chunks successfully",
            "token_count": 0,
            "model_used": "SLM"
        })
        
        return {
            "raw_text": raw_text,
            "chunks": chunks,
            "metadata": metadata
        }
        
    except RobotsDisallowedError as e:
        error_msg = str(e)
        logger.warning(f"Scraper blocked: {error_msg}")
        await broadcaster.send_event(thread_id, {
            "type": "error",
            "agent": "scraper",
            "content": f"Access Denied: {error_msg}",
            "token_count": 0,
            "model_used": "SLM"
        })
        raise
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Scraper error: {error_msg}")
        await broadcaster.send_event(thread_id, {
            "type": "error",
            "agent": "scraper",
            "content": f"System Error: {error_msg}",
            "token_count": 0,
            "model_used": "SLM"
        })
        raise
