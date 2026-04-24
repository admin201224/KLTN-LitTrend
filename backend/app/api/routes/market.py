"""
Market Data API Routes
Expose thống kê thị trường văn học mạng và trigger manual crawl.
"""
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks

from backend.app.core.config import get_settings
from backend.app.services import market_db, market_rag, market_crawler, qdrant_utils

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/stats")
async def get_market_overview():
    """Trả về tổng quan thị trường văn học mạng (tất cả thể loại, tất cả nền tảng)."""
    try:
        summary = await market_db.get_market_summary()
        kb_ready = await market_rag.is_market_kb_ready()
        return {
            **summary,
            "market_kb_ready": kb_ready
        }
    except Exception as e:
        logger.error(f"Market overview error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/genre/{genre}")
async def get_genre_stats(genre: str):
    """
    Trả về thống kê chi tiết của một thể loại.
    VD: /api/v1/market/genre/Tiên%20Hiệp
    """
    stats = await market_db.query_genre_stats(genre)
    benchmarks = await market_db.query_revenue_benchmarks(genre)
    platforms = await market_db.query_platform_stats("VN")

    if not stats and not benchmarks:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy dữ liệu cho thể loại: {genre}"
        )

    return {
        "genre": genre,
        "historical_stats": stats,
        "revenue_benchmarks": benchmarks,
        "vn_platforms": platforms
    }


@router.post("/refresh")
async def trigger_crawl(background_tasks: BackgroundTasks):
    """
    Trigger crawler thủ công: cào lại bảng xếp hạng từ tangthuvien.vn và truyenfull.vn,
    sau đó re-index market_kb trong Qdrant.
    """
    background_tasks.add_task(_run_crawl_and_index)
    return {
        "message": "Crawl đã được kích hoạt chạy nền. Kiểm tra logs để theo dõi tiến trình.",
        "platforms": ["tangthuvien.vn", "truyenfull.vn"]
    }


async def _run_crawl_and_index():
    """Background task: crawl + AI enrichment + re-index."""
    try:
        result = await market_crawler.run_full_crawl()
        ai = result.get("ai_insights", {})
        logger.info(
            f"Crawl completed: saved={result.get('total_saved')}, "
            f"reindexed={result.get('market_kb_reindexed')}, "
            f"ai_summary='{ai.get('summary', 'n/a')}'"
        )
    except Exception as e:
        logger.error(f"Background crawl failed: {e}")


@router.get("/platforms")
async def get_platform_stats(region: str = "VN"):
    """Trả về thống kê các nền tảng đọc truyện."""
    platforms = await market_db.query_platform_stats(region)
    if not platforms:
        raise HTTPException(status_code=404, detail="Không có dữ liệu nền tảng")
    return {"region": region, "platforms": platforms}


@router.get("/kb-status")
async def get_kb_status():
    """Kiểm tra trạng thái Market Knowledge Base trong Qdrant."""
    settings = get_settings()
    ready = await market_rag.is_market_kb_ready()
    run_collections = await qdrant_utils.list_run_collections()
    return {
        "collection": "market_kb",
        "ready": ready,
        "message": "Market Knowledge Base sẵn sàng" if ready else "Market KB chưa được index",
        "run_collections_count": len(run_collections),
        "dumpling_enabled": bool(settings.DUMPLING_API_KEY),
    }


@router.post("/qdrant-cleanup")
async def trigger_qdrant_cleanup(keep_last_n: int = 10):
    """
    Xóa các run_* collections cũ trong Qdrant thủ công.
    Param: keep_last_n (default 10) — số collections gần nhất giữ lại.
    """
    result = await qdrant_utils.cleanup_old_run_collections(keep_last_n=keep_last_n)
    return {
        "message": f"Cleanup xong: đã xóa {result['deleted']}, giữ lại {result['kept']}",
        **result,
    }


@router.post("/qdrant-cleanup-all")
async def trigger_qdrant_cleanup_all(force: bool = False):
    """
    Xóa TOÀN BỘ run_* collections trong Qdrant — doanh nghiệp: giải quyết Qdrant chạy chậm ~2phút khi restart.

    **Cảnh báo**: thao tác này không thể hoàn tác. Bật `force=true` để xác nhận.
    Các analysis run cũ trong DB vẫn giữ nguyên (chỉ xóa vector cache, không xóa kết quả).
    """
    if not force:
        run_cols = await qdrant_utils.list_run_collections()
        return {
            "warning": "Thao tác này sẽ xóa toàn bộ run_* collections. Gọi lại với ?force=true để xác nhận.",
            "run_collections_found": len(run_cols),
            "collections": run_cols[:20],  # hiển thị tối đa 20
        }

    result = await qdrant_utils.delete_all_run_collections()
    return {
        "message": f"✅ Đã xóa toàn bộ {result['deleted']} run_* collections. Qdrant sẽ khởi động nhanh hơn lần sau.",
        **result,
    }


@router.get("/crawl-status")
async def get_crawl_status():
    """Trả về trạng thái cấu hình tất cả scrapers và AI enrichment."""
    settings = get_settings()
    dumpling_on = bool(settings.DUMPLING_API_KEY)
    firecrawl_on = bool(settings.FIRECRAWL_API_KEY)
    ai_on = bool(settings.GOOGLE_API_KEY)
    run_cols = await qdrant_utils.list_run_collections()

    # Xác định scraper đang active (theo thứ tự ưu tiên)
    if dumpling_on:
        active_scraper = "Dumpling AI"
    elif firecrawl_on:
        active_scraper = "Firecrawl"
    else:
        active_scraper = "Jina AI (free fallback)"

    return {
        "active_scraper": active_scraper,
        "scrapers": {
            "dumpling_ai": {
                "enabled": dumpling_on,
                "priority": 1,
                "endpoint": "https://app.dumplingai.com/api/v1/scrape",
            },
            "firecrawl": {
                "enabled": firecrawl_on,
                "priority": 2,
                "endpoint": "https://api.firecrawl.dev/v1/scrape",
            },
            "jina_ai": {
                "enabled": True,   # Luôn available, không cần key
                "priority": 3,
                "endpoint": "https://r.jina.ai/<url>",
                "note": "Free, không cần API key",
            },
            "httpx_fallback": {
                "enabled": True,
                "priority": 4,
                "note": "Raw HTML — có thể bị block bởi Cloudflare",
            },
        },
        "ai_enrichment": {
            "enabled": ai_on,
            "model": settings.SLM_MODEL if ai_on else None,
            "tasks": [
                "Tóm tắt xu hướng (summary)",
                "Trích xuất thể loại hot (top_genres)",
                "Novel nổi bật (notable_novels)",
                "Cơ hội thương mại hoá (market_insight)",
            ],
        },
        "platforms": ["tangthuvien.vn", "truyenfull.vn"],
        "qdrant_run_collections": len(run_cols),
        "qdrant_keep_last_n": settings.QDRANT_KEEP_LAST_N_RUNS,
    }
