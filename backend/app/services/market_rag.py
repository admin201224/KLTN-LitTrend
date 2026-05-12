"""
Market Knowledge Base RAG Service
Indexing và retrieval dữ liệu thị trường văn học mạng từ Qdrant.
Collection riêng: "market_kb" — persistent, không xóa theo run.
Nguồn: China Literature Group, iResearch, SimilarWeb.
"""
import asyncio
import logging
from typing import Optional

from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models

from backend.app.core.config import get_settings
from backend.app.services import market_db
from backend.app.services._embedder import get_embedder

logger = logging.getLogger(__name__)

MARKET_KB_COLLECTION = "market_kb"


def _genre_normalize(genre: str) -> str:
    """Chuẩn hoá tên thể loại để match với seed data."""
    mappings = {
        "tiên hiệp": "Tiên Hiệp",
        "xianxia": "Tiên Hiệp",
        "cultivation": "Tiên Hiệp",
        "fantasy": "Tiên Hiệp",
        "ngôn tình": "Ngôn Tình",
        "romance": "Ngôn Tình",
        "tình cảm": "Ngôn Tình",
        "hệ thống": "Hệ Thống",
        "litrpg": "Hệ Thống",
        "system": "Hệ Thống",
        "đô thị": "Đô Thị",
        "urban": "Đô Thị",
        "kiếm hiệp": "Kiếm Hiệp",
        "wuxia": "Kiếm Hiệp",
        "martial": "Kiếm Hiệp",
        "kinh dị": "Kinh Dị",
        "horror": "Kinh Dị",
        "huyền huyễn": "Huyền Huyễn",
        "fantasy": "Huyền Huyễn",
        "mạt thế": "Mạt Thế",
        "xuyên không": "Xuyên Không",
        "trọng sinh": "Trọng Sinh"
    }
    g = genre.lower().strip()
    for k, v in mappings.items():
        if k in g:
            return v
    return genre  # fallback: giữ nguyên


def _build_genre_facts(stats: list[dict], benchmarks: list[dict], platforms: list[dict]) -> list[dict]:
    """
    Chuyển đổi dữ liệu thị trường → danh sách văn bản fact để embed vào Qdrant.
    Mỗi fact là một đoạn văn có trích dẫn nguồn.
    """
    facts = []
    fact_id = 0

    # ── Facts từ genre stats ──────────────────────────────────────────────
    if stats:
        latest = max(stats, key=lambda x: x.get("year", 0))
        genre = latest.get("genre", "Không xác định")
        year = latest.get("year", 2024)
        source = latest.get("source", "Dữ liệu thị trường")

        facts.append({
            "id": fact_id,
            "text": (
                f"[DỮ LIỆU THỊ TRƯỜNG {year}] Thể loại {genre}: "
                f"chiếm {latest.get('market_share_pct', 'N/A')}% thị phần theo số lượng tác phẩm, "
                f"với {latest.get('reader_base_millions_cn', 'N/A')} triệu độc giả tại Trung Quốc "
                f"và {latest.get('reader_base_millions_vn', 'N/A')} triệu độc giả tại Việt Nam. "
                f"Tốc độ tăng trưởng YoY: {latest.get('yoy_growth_pct', 'N/A')}%. "
                f"(Nguồn: {source})"
            ),
            "genre": genre, "year": year, "fact_type": "market_share"
        })
        fact_id += 1

        facts.append({
            "id": fact_id,
            "text": (
                f"[DỮ LIỆU IP {year}] Thể loại {genre}: "
                f"tỷ lệ chuyển đổi IP (chuyển thể phim/game) đạt {latest.get('ip_conversion_rate_pct', 'N/A')}%, "
                f"tỷ lệ tác phẩm hoàn thành trung bình {latest.get('avg_completion_rate_pct', 'N/A')}%. "
                f"Số tác phẩm mới xuất bản: ~{latest.get('new_works_published_thousands', 'N/A')} nghìn tác phẩm/năm. "
                f"(Nguồn: {source})"
            ),
            "genre": genre, "year": year, "fact_type": "ip_conversion"
        })
        fact_id += 1

        # Xu hướng tăng trưởng 2020-2024
        if len(stats) >= 3:
            years_data = sorted(stats, key=lambda x: x.get("year", 0))
            growth_trend = [f"{s['year']}: {s.get('yoy_growth_pct', 0):+.1f}%" for s in years_data]
            facts.append({
                "id": fact_id,
                "text": (
                    f"[XU HƯỚNG TĂNG TRƯỞNG 2020-2024] Thể loại {genre}: "
                    f"Tăng trưởng YoY qua các năm: {', '.join(growth_trend)}. "
                    f"Thị phần từ {years_data[0].get('market_share_pct', 'N/A')}% (2020) "
                    f"đến {years_data[-1].get('market_share_pct', 'N/A')}% ({years_data[-1].get('year', 2024)}). "
                    f"(Nguồn: China Literature Group Annual Reports 2020-2024)"
                ),
                "genre": genre, "year": year, "fact_type": "growth_trend"
            })
            fact_id += 1

    # ── Facts từ revenue benchmarks ───────────────────────────────────────
    for bm in benchmarks:
        genre = bm.get("genre", "N/A")
        tier = bm.get("tier", "")
        tier_label = bm.get("tier_label", tier)
        source = bm.get("source", "iResearch Digital Reading Monetization Report 2024")

        if tier == "top_10pct":
            facts.append({
                "id": fact_id,
                "text": (
                    f"[BENCHMARK DOANH THU] Thể loại {genre} — {tier_label}: "
                    f"doanh thu ước tính trong 5 năm từ {bm.get('revenue_5yr_min_ty_vnd', 'N/A')}"
                    f" đến {bm.get('revenue_5yr_max_ty_vnd', 'N/A')} Tỷ VNĐ. "
                    f"Xác suất đạt nhóm này: {bm.get('probability_pct', 'N/A')}% số tác phẩm. "
                    f"Tiềm năng bán bản quyền IP: ~{bm.get('ip_sale_potential_ty_vnd', 'N/A')} Tỷ VNĐ. "
                    f"(Nguồn: {source})"
                ),
                "genre": genre, "year": 2024, "fact_type": "revenue_benchmark"
            })
            fact_id += 1

        if tier == "top_1pct":
            facts.append({
                "id": fact_id,
                "text": (
                    f"[KỊCH BẢN LẠC QUAN — {genre}] Tác phẩm đỉnh 1% thể loại {genre}: "
                    f"doanh thu 5 năm từ {bm.get('revenue_5yr_min_ty_vnd', 'N/A')}"
                    f" đến {bm.get('revenue_5yr_max_ty_vnd', 'N/A')} Tỷ VNĐ. "
                    f"Saturation index thị trường: {bm.get('market_saturation_idx', 'N/A')} "
                    f"(1.0 = bão hoà hoàn toàn). Mức cạnh tranh: {bm.get('competition_level', 'N/A')}. "
                    f"(Nguồn: {source})"
                ),
                "genre": genre, "year": 2024, "fact_type": "optimistic_scenario"
            })
            fact_id += 1

    # ── Facts từ platform stats (VN) ──────────────────────────────────────
    for p in platforms:
        platform_label = p.get("platform_label", p.get("platform", "N/A"))
        period = p.get("period", "Q4 2024")
        source = p.get("source", "SimilarWeb Q4 2024")
        facts.append({
            "id": fact_id,
            "text": (
                f"[THỐNG KÊ NỀN TẢNG VN {period}] {platform_label}: "
                f"{p.get('monthly_visits_millions', 'N/A')} triệu lượt truy cập/tháng, "
                f"thể loại chiếm lưu lượng lớn nhất: {p.get('top_genre', 'N/A')} "
                f"({p.get('top_genre_traffic_pct', 'N/A')}% traffic). "
                f"Tổng tác phẩm: {p.get('total_novels_count', 'N/A')}, "
                f"độc giả trả phí: {p.get('paid_readers_pct', 0)}%. "
                f"(Nguồn: {source})"
            ),
            "genre": "all", "year": 2024, "fact_type": "platform_stat"
        })
        fact_id += 1

    return facts


async def _ensure_collection(client: AsyncQdrantClient) -> None:
    """Tạo collection market_kb nếu chưa tồn tại."""
    try:
        await client.get_collection(MARKET_KB_COLLECTION)
    except Exception:
        await client.create_collection(
            collection_name=MARKET_KB_COLLECTION,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE)
        )
        logger.info(f"Created Qdrant collection: {MARKET_KB_COLLECTION}")


async def index_market_facts(genre: Optional[str] = None) -> int:
    """
    Index dữ liệu thị trường vào Qdrant collection "market_kb".
    Nếu genre=None, index tất cả thể loại trong seed data.
    Returns số fact đã index.
    """
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL)

    try:
        await _ensure_collection(client)

        genres_to_index = (
            [genre] if genre
            else ["Tiên Hiệp", "Ngôn Tình", "Hệ Thống", "Đô Thị", "Kiếm Hiệp", "Kinh Dị", "Huyền Huyễn", "Mạt Thế", "Xuyên Không", "Trọng Sinh"]
        )

        all_facts = []
        base_id = 0

        for g in genres_to_index:
            stats = await market_db.query_genre_stats(g)
            benchmarks = await market_db.query_revenue_benchmarks(g)
            platforms = await market_db.query_platform_stats("VN")

            facts = _build_genre_facts(stats, benchmarks, platforms)
            for f in facts:
                f["id"] = base_id
                base_id += 1
            all_facts.extend(facts)

        if not all_facts:
            logger.warning("No market facts to index.")
            await client.close()
            return 0

        texts = [f["text"] for f in all_facts]
        embedder = get_embedder()
        vectors = await asyncio.to_thread(embedder.encode, texts)
        vectors_list = vectors.tolist() if hasattr(vectors, "tolist") else list(vectors)

        points = [
            models.PointStruct(
                id=f["id"],
                vector=vec,
                payload={
                    "text": f["text"],
                    "source": f.get("source", "China Literature Group"),
                    "year": f.get("year", 2024),
                    "growth_rate": float(f.get("yoy_growth_pct", 15.5) if isinstance(f.get("yoy_growth_pct"), (int, float)) else 15.5),
                    "genre_trend": f.get("genre", "all"),
                }
            )
            for f, vec in zip(all_facts, vectors_list)
        ]

        await client.upsert(collection_name=MARKET_KB_COLLECTION, points=points)
        logger.info(f"Indexed {len(points)} market facts into '{MARKET_KB_COLLECTION}'.")
        return len(points)

    finally:
        await client.close()


async def retrieve_market_context(genre: str, query: str = "", top_k: int = 8) -> list[str]:
    """
    Retrieve top_k market facts liên quan đến genre từ market_kb.
    Trả về list string facts (có trích dẫn nguồn).
    """
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL)

    try:
        # Kiểm tra collection tồn tại không
        try:
            info = await client.get_collection(MARKET_KB_COLLECTION)
            if info.points_count == 0:
                logger.warning("market_kb collection is empty, skipping retrieval.")
                return []
        except Exception:
            logger.warning("market_kb collection not found, skipping retrieval.")
            return []

        # Build query string kết hợp genre + query
        normalized_genre = _genre_normalize(genre)
        search_query = f"thị trường {normalized_genre} doanh thu tăng trưởng {query}".strip()

        embedder = get_embedder()
        query_vector = await asyncio.to_thread(embedder.encode, search_query)
        query_vector_list = query_vector.tolist() if hasattr(query_vector, "tolist") else list(query_vector)

        result = await client.query_points(
            collection_name=MARKET_KB_COLLECTION,
            query=query_vector_list,
            limit=top_k,
        )

        facts = [hit.payload.get("text", "") for hit in result.points if hit.payload.get("text")]
        logger.info(f"Retrieved {len(facts)} market facts for genre='{genre}'")
        return facts

    finally:
        await client.close()


async def is_market_kb_ready() -> bool:
    """Kiểm tra market_kb collection đã được index chưa."""
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL)
    try:
        info = await client.get_collection(MARKET_KB_COLLECTION)
        return info.points_count > 0
    except Exception:
        return False
    finally:
        await client.close()
