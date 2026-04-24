import ssl
import urllib.request
import urllib.robotparser
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup
import asyncio

from sentence_transformers import SentenceTransformer
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models

from backend.app.core.config import get_settings
from backend.app.core.exceptions import RobotsDisallowedError

# Initialize singleton embedder at module level to avoid reloading per request
_embedder = SentenceTransformer('all-MiniLM-L6-v2')

def _check_robots(url: str) -> None:
    parsed_url = urlparse(url)
    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(robots_url)
    
    try:
        # Ignore SSL verification for robots fetch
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
        # If we can't fetch robots.txt, we assume it's allowed
        pass
        
    if not rp.can_fetch("*", url):
        raise RobotsDisallowedError(f"Scraping disallowed by robots.txt for URL: {url}")

async def _fetch_text(url: str) -> str:
    async with httpx.AsyncClient(follow_redirects=True, verify=False) as client:
        response = await client.get(url, timeout=15.0)
        response.raise_for_status()
        
    soup = BeautifulSoup(response.text, "lxml")
    
    # Remove script, style, nav, footer, header, aside
    for elem in soup(["script", "style", "nav", "footer", "header", "aside"]):
        elem.decompose()
        
    text = soup.get_text(separator=' ')
    # Clean whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    cleaned_text = '\n'.join(chunk for chunk in chunks if chunk)
    return cleaned_text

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
    
    collection_name = f"run_{run_id}"
    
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
    vectors = await asyncio.to_thread(_embedder.encode, chunks)
    vectors_list = vectors.tolist() if hasattr(vectors, "tolist") else list(vectors)
    
    # Prepare points with full chunk_text payload so retrieval has full context
    points = [
        models.PointStruct(
            id=i,
            vector=vector,
            payload={
                "chunk_index": i,
                "source_url": url,
                "run_id": run_id,
                "chunk_text": chunk,                # full text — DO NOT truncate
                "chunk_text_preview": chunk[:100],  # preview kept for UI display only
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
    await asyncio.to_thread(_check_robots, url)
    text = await _fetch_text(url)
    chunks = _chunk_text(text)
    await _embed_and_store(chunks, run_id, url)
    
    return {
        "chunks_count": len(chunks),
        "chunks": chunks,
        "raw_text": text,
        "collection": f"run_{run_id}"
    }

async def retrieve(query: str, run_id: str, top_k: int = 5) -> list[str]:
    """Retrieve top_k chunks from Qdrant associated with run_id."""
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL)
    
    collection_name = f"run_{run_id}"
    
    query_vector = await asyncio.to_thread(_embedder.encode, query)
    query_vector_list = query_vector.tolist() if hasattr(query_vector, "tolist") else list(query_vector)
    
    search_result = await client.query_points(
        collection_name=collection_name,
        query=query_vector_list,
        limit=top_k
    )
    
    await client.close()
    
    # Return full chunk_text so agents receive complete context, not just 100-char preview
    return [hit.payload.get("chunk_text", hit.payload.get("chunk_text_preview", "")) for hit in search_result.points]
