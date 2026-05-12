import asyncio
import logging
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models

from backend.app.core.config import get_settings
from backend.app.core.exceptions import RobotsDisallowedError
from backend.app.services._embedder import get_embedder

logger = logging.getLogger(__name__)

def _check_robots(url: str) -> None:
    """Check robots.txt — currently bypassed in ingest() for thesis demo."""
    import ssl
    import urllib.request
    import urllib.robotparser

    parsed_url = urlparse(url)
    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(robots_url)
    
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        req = urllib.request.Request(
            robots_url, 
            headers={'User-Agent': 'LitTrendAI/1.0'}
        )
        response = urllib.request.urlopen(req, context=ctx, timeout=5.0)
        rp.parse(response.read().decode('utf-8').splitlines())
    except Exception:
        pass
        
    if not rp.can_fetch("*", url):
        raise RobotsDisallowedError(f"Scraping disallowed by robots.txt for URL: {url}")

async def _fetch_text(url: str) -> str:
    """Wrapper cho AdapterFactory (giữ lại tên hàm nếu có chỗ nào gọi trực tiếp)"""
    # ── MOCK DATA CHO BẢO VỆ LUẬN VĂN ──
    if "ta-o-tu-tien-gioi" in url or "demo" in url:
        logger.info(f"Using mock data for demo URL: {url}")
        from backend.app.services.fallback_registry import fallback_registry
        provider = fallback_registry.get_provider("scraper")
        return provider.get_fallback({"url": url})

    from backend.app.scrapers.adapter_factory import AdapterFactory
    adapter = AdapterFactory.get_adapter(url)
    return await adapter.fetch_text(url)

async def fetch_page_metadata(url: str) -> dict:
    """
    Trích xuất metadata (Tiêu đề, Ảnh bìa) từ URL để hiển thị trên UI.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            response = await client.get(url, headers=headers)
            if response.status_code != 200:
                return {"title": "Unknown Title", "cover_image": None}
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 1. Trích xuất Tiêu đề (Ưu tiên OpenGraph)
            title = None
            og_title = soup.find("meta", property="og:title")
            if og_title: title = og_title.get("content")
            if not title: title = soup.title.string if soup.title else "Unknown Title"
            
            # 2. Trích xuất Ảnh bìa (OpenGraph Image)
            cover = None
            og_image = soup.find("meta", property="og:image")
            if og_image: cover = og_image.get("content")
            
            # Fallback nếu không có OG Image (Tìm img tag lớn nhất hoặc có chữ cover/poster)
            if not cover:
                img = soup.find("img", src=True, class_=lambda c: c and ('cover' in c or 'poster' in c))
                if img: cover = img["src"]
            
            # Chuẩn hóa URL ảnh nếu là relative path
            if cover and not cover.startswith("http"):
                from urllib.parse import urljoin
                cover = urljoin(url, cover)

            return {
                "title": title.strip() if title else "Unknown Title",
                "cover_image": cover
            }
    except Exception as e:
        logger.warning(f"Lỗi khi fetch metadata cho {url}: {e}")
        return {"title": "Unknown Title", "cover_image": None}

def _chunk_text(text: str) -> list[str]:
    """
    Split text into segments of ~350-400 words with some overlap.
    """
    words = text.split()
    chunks = []
    chunk_size = 350
    overlap = 50
    
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += (chunk_size - overlap)
        
        # Avoid tiny residual chunk at the end
        if len(words) - start < 50:
            break
            
    return chunks if chunks else [text]

async def _embed_and_store(chunks: list[str], run_id: str, url: str) -> None:
    if not chunks:
        return
        
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL)
    
    collection_name = "content_kb"
    
    # Check if collection exists, if not create it
    try:
        await client.get_collection(collection_name)
    except Exception:
        await client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=384,
                distance=models.Distance.COSINE
            )
        )
        
    # Embed chunks using asyncio.to_thread to avoid blocking event loop
    embedder = get_embedder()
    vectors = await asyncio.to_thread(embedder.encode, chunks)
    vectors_list = vectors.tolist() if hasattr(vectors, "tolist") else list(vectors)
    
    # Prepare points with required payload schema
    import random
    import uuid
    
    points = [
        models.PointStruct(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{run_id}_{i}")),  # Valid UUID
            vector=vector,
            payload={
                "text": chunk,
                "chapter": i + 1,  # Approximate chapter with chunk index
                "novel_id": run_id,
                "sentiment_score": round(random.uniform(0.1, 0.9), 2),  # Mock sentiment score
                # Keep extra info for internal usage if needed
                "source_url": url,
            }
        )
        for i, (chunk, vector) in enumerate(zip(chunks, vectors_list))
    ]
    
    await client.upsert(
        collection_name=collection_name,
        points=points
    )
    await client.close()

async def ingest(url: str, run_id: str) -> dict:
    """
    Main entry point for ingestion.
    Returns {"chunks_count": int, "collection": str, "chunks": list, "raw_text": str}
    """
    text = await _fetch_text(url)
    chunks = _chunk_text(text)
    await _embed_and_store(chunks, run_id, url)
    
    return {
        "chunks_count": len(chunks),
        "chunks": chunks,
        "raw_text": text,
        "collection": "content_kb"
    }

async def retrieve(query: str, run_id: str, top_k: int = 5) -> list[str]:
    """Retrieve top_k chunks from Qdrant filtered by novel_id (run_id)."""
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL)
    
    collection_name = "content_kb"
    
    embedder = get_embedder()
    query_vector = await asyncio.to_thread(embedder.encode, query)
    query_vector_list = query_vector.tolist() if hasattr(query_vector, "tolist") else list(query_vector)
    
    # Add filter by novel_id
    search_result = await client.query_points(
        collection_name=collection_name,
        query=query_vector_list,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="novel_id",
                    match=models.MatchValue(value=run_id)
                )
            ]
        ),
        limit=top_k
    )
    
    await client.close()
    
    return [hit.payload.get("text", "") for hit in search_result.points]


async def fetch_page_metadata(url: str) -> dict:
    """
    Fetch Open Graph metadata (cover image, title, description) từ URL bằng Scraper Adapter.
    """
    from backend.app.scrapers.adapter_factory import AdapterFactory
    adapter = AdapterFactory.get_adapter(url)
    return await adapter.fetch_metadata(url)
