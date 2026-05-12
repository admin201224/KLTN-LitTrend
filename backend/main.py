import os
# Suppress Keras/TF warnings and fix potential import crashes on Windows
os.environ["USE_TF"] = "0"
os.environ["USE_JAX"] = "0"
os.environ["TRANSFORMERS_NO_AD_HOC_KERAS"] = "1"

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from qdrant_client import AsyncQdrantClient

from backend.app.api.router import api_router
from backend.app.core.config import get_settings
from backend.app.core import observability
from backend.app.services import run_store, market_db, market_rag, qdrant_utils

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    observability.init_tracing()
    await run_store.init_db()
    
    from backend.app.db.sqlite_manager import init_db as init_sqlite_db
    init_sqlite_db()

    # ── Bước 1: Dọn dẹp Qdrant collections cũ (trước khi Qdrant load hết)
    try:
        keep_n = settings.QDRANT_KEEP_LAST_N_RUNS
        logger.info(f"Qdrant cleanup: removing old run_* collections (keeping last {keep_n})...")
        cleanup_result = await qdrant_utils.cleanup_old_run_collections(keep_last_n=keep_n)
        logger.info(
            f"Qdrant cleanup done: deleted={cleanup_result['deleted']}, "
            f"kept={cleanup_result['kept']}, errors={cleanup_result['errors']}"
        )
    except Exception as e:
        logger.warning(f"Qdrant cleanup failed (non-fatal): {e}")

    # ── Bước 2: Init market DB + seed data
    await market_db.init_market_tables()
    await market_db.seed_market_data()

    # ── Bước 3: Index market knowledge base vào Qdrant
    try:
        if not await market_rag.is_market_kb_ready():
            logger.info("Indexing market knowledge base into Qdrant...")
            count = await market_rag.index_market_facts()
            logger.info(f"Market KB indexed: {count} facts.")
        else:
            logger.info("Market KB already indexed, skipping.")
    except Exception as e:
        logger.warning(f"Market KB indexing failed (non-fatal): {e}")

    # ── Bước 4: Log Dumpling AI status
    logger.info(
        f"Dumpling AI: {'[ENABLED]' if settings.DUMPLING_API_KEY else '[DISABLED — set DUMPLING_API_KEY to enable]'}"
    )

    # Logs confirmation that environment variables are loaded and validated
    logger.info("Environment validated successfully via pydantic-settings.")
    logger.info(f"Loaded OPENAI_API_KEY: {'[SET]' if settings.OPENAI_API_KEY else '[MISSING]'}")
    logger.info(f"Loaded LANGSMITH_API_KEY: {'[SET]' if settings.LANGSMITH_API_KEY else '[MISSING]'}")
    logger.info(f"Targeting Qdrant URL: {settings.QDRANT_URL}")

    # Initialize client safely inside the event loop
    qdrant_client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=5.0)
    app.state.qdrant_client = qdrant_client

    yield

    # Teardown logic
    await qdrant_client.close()
    logger.info("Qdrant client connection properly closed.")


app = FastAPI(title="KLTN Backend", lifespan=lifespan)

@app.get("/health")
async def root_health():
    """Root health check for Docker / load balancers."""
    return {"status": "ok"}

@app.middleware("http")
async def no_cache_js_css(request: Request, call_next):
    """Prevent browser caching of JS/CSS during development."""
    response: Response = await call_next(request)
    path = request.url.path
    if path.endswith(".js") or path.endswith(".css"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

app.include_router(api_router, prefix="/api")

# Serve frontend static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")
