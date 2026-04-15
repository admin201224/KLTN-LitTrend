import asyncio
from fastapi import APIRouter
from qdrant_client import QdrantClient
from backend.app.core.config import get_settings

router = APIRouter()


@router.get("/status")
async def health_check():
    """General server health check."""
    return {"status": "ok"}


@router.get("/qdrant")
async def check_qdrant_health():
    """Check connection to Qdrant collection."""
    settings = get_settings()
    try:
        def _check():
            client = QdrantClient(url=settings.QDRANT_URL, timeout=3.0)
            client.get_collections()
        await asyncio.to_thread(_check)
        return {"status": "connected"}
    except Exception:
        return {"status": "disconnected"}
