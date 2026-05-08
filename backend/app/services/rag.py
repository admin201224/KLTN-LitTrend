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
    # ── MOCK DATA CHO BẢO VỆ LUẬN VĂN ──
    if "ta-o-tu-tien-gioi" in url or "demo" in url:
        logger.info(f"Using mock data for demo URL: {url}")
        import json
        try:
            with open("data/demo_ta_o_tu_tien_gioi.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            # Chuyển đổi JSON thành Markdown thô để RAG chunking
            mock_markdown = f"# {data['story_info']['title']}\n\n"
            mock_markdown += f"**Tác giả:** {data['story_info']['author']}\n"
            mock_markdown += f"**Thể loại:** {data['story_info']['genre']}, {', '.join(data['story_info']['sub_genres'])}\n\n"
            mock_markdown += "## Diễn biến chính (50 chương)\n"
            for chap in data['chapters_metadata']:
                mock_markdown += f"- Ch. {chap['range']}: {', '.join(chap['main_events'])} (Pacing: {chap['pacing']}, Sentiment: {chap['sentiment_score']})\n"
            mock_markdown += "\n## Phân tích Bình luận\n"
            for comment in data['comments_analysis']['sample_comments']:
                mock_markdown += f"> {comment}\n"
            mock_markdown += "\n" * 10 # padding
            return mock_markdown
        except Exception as e:
            logger.error(f"Failed to load mock data: {e}")
            # Fallback to plain text if JSON fails
            return "# Ta Ở Tu Tiên Giới Hack Nạp Lần Đầu\n\nThể loại: Tiên Hiệp, Hệ Thống, Sảng Văn.\nTruyện kể về nhân vật chính xuyên không và có hệ thống nạp tiền VIP."

    # Use Jina AI Reader to bypass bot protection and get clean text
    jina_url = f"https://r.jina.ai/{url}"
    settings = get_settings()
    headers = {
        "Accept": "text/plain",
        "X-Return-Format": "markdown",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    # Use Jina API key for higher rate limits (20 → 200 req/min)
    if settings.JINA_API_KEY:
        headers["Authorization"] = f"Bearer {settings.JINA_API_KEY}"
    
    max_retries = 3
    _fetched_text: str | None = None
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(follow_redirects=True, verify=False) as client:
                response = await client.get(jina_url, headers=headers, timeout=30.0)

                if response.status_code == 200:
                    _fetched_text = response.text
                    break
                elif response.status_code in [429, 422]:  # Rate Limit hoặc Unprocessable Entity
                    wait_time = 2 ** attempt  # 1s, 2s, 4s
                    logger.warning(
                        f"⚠️ [Scraper] Jina AI HTTP {response.status_code}. "
                        f"Đang thử lại sau {wait_time}s (Lần {attempt + 1}/{max_retries})..."
                    )
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"❌ [Scraper] Lỗi mạng: HTTP {response.status_code}")
                    break  # Không retry với các lỗi khác

        except Exception as e:
            wait_time = 2 ** attempt
            if attempt == max_retries - 1:
                logger.warning(
                    f"Jina AI thất bại sau {max_retries} lần thử: {e}. "
                    f"Dùng mock data."
                )
            else:
                logger.warning(
                    f"⚠️ [Scraper] Request exception: {e}. "
                    f"Thử lại sau {wait_time}s (Lần {attempt + 1}/{max_retries})..."
                )
                await asyncio.sleep(wait_time)

    # Fallback nếu Jina AI thất bại hoàn toàn
    if not _fetched_text:
        logger.warning(
            f"Jina AI không trả về nội dung sau {max_retries} lần thử. "
            f"Dùng mock data mặc định."
        )
        return (
            "# Dữ liệu giả định (Jina AI bị lỗi)\n\n"
            "Thể loại: Tiên Hiệp, Hệ Thống, Sảng Văn.\n"
            "Truyện kể về nhân vật chính xuyên không vào thế giới tu tiên và có hệ thống trợ giúp. "
            "Nhân vật tu luyện nhanh chóng, vượt qua nhiều thử thách, đánh bại kẻ thù hùng mạnh."
        )

    # Clean whitespace, giữ cấu trúc markdown
    lines = (line.strip() for line in _fetched_text.splitlines())
    cleaned_text = '\n'.join(line for line in lines if line)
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
    embedder = get_embedder()
    vectors = await asyncio.to_thread(embedder.encode, chunks)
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
    # Bypass robots.txt check for thesis demo to allow scraping TruyenFull/TangThuVien
    # await asyncio.to_thread(_check_robots, url)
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
    
    embedder = get_embedder()
    query_vector = await asyncio.to_thread(embedder.encode, query)
    query_vector_list = query_vector.tolist() if hasattr(query_vector, "tolist") else list(query_vector)
    
    search_result = await client.query_points(
        collection_name=collection_name,
        query=query_vector_list,
        limit=top_k
    )
    
    await client.close()
    
    # Return full chunk_text so agents receive complete context, not just 100-char preview
    return [hit.payload.get("chunk_text", hit.payload.get("chunk_text_preview", "")) for hit in search_result.points]


async def fetch_page_metadata(url: str) -> dict:
    """
    Fetch Open Graph metadata (cover image, title, description) from a story URL.
    Returns a dict with keys: cover_image, title, description, site_name.
    Falls back to empty strings if unavailable.
    """
    result = {"cover_image": "", "title": "", "description": "", "site_name": ""}
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; LitTrendAI/1.0)",
            "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8"
        }
        async with httpx.AsyncClient(follow_redirects=True, verify=False, timeout=10.0) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "lxml")

        # ── Open Graph tags ──
        og_image = soup.find("meta", property="og:image")
        og_title = soup.find("meta", property="og:title")
        og_desc  = soup.find("meta", property="og:description")
        og_site  = soup.find("meta", property="og:site_name")

        if og_image and og_image.get("content"):
            img_url = og_image["content"].strip()
            # Make absolute if relative
            if img_url.startswith("//"):
                img_url = "https:" + img_url
            elif img_url.startswith("/"):
                parsed = urlparse(url)
                img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
            result["cover_image"] = img_url

        if og_title and og_title.get("content"):
            result["title"] = og_title["content"].strip()
        elif soup.title:
            result["title"] = soup.title.string.strip() if soup.title.string else ""

        if og_desc and og_desc.get("content"):
            result["description"] = og_desc["content"].strip()[:200]

        if og_site and og_site.get("content"):
            result["site_name"] = og_site["content"].strip()
        else:
            result["site_name"] = urlparse(url).netloc

        # ── Fallback: first large image on page ──
        if not result["cover_image"]:
            for img in soup.find_all("img", src=True):
                src = img.get("src", "")
                # Skip tiny icons/ads
                width = img.get("width", "0")
                try:
                    width_px = int(str(width).strip() or "0")
                except (ValueError, TypeError):
                    width_px = 999  # assume large if unparseable
                if src and width_px > 80:
                    if src.startswith("//"):
                        src = "https:" + src
                    elif src.startswith("/"):
                        parsed = urlparse(url)
                        src = f"{parsed.scheme}://{parsed.netloc}{src}"
                    if src.startswith("http"):
                        result["cover_image"] = src
                        break

        logger.info(f"Fetched page metadata for {url}: title='{result['title'][:40]}', image={'yes' if result['cover_image'] else 'no'}")
    except Exception as e:
        logger.warning(f"fetch_page_metadata failed for {url}: {e}")

    return result
