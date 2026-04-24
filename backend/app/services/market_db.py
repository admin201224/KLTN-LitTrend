"""
Market Database Service
Quản lý dữ liệu thị trường văn học mạng từ các báo cáo thực tế.
Nguồn: China Literature Group Annual Reports, iResearch, SimilarWeb.
"""
import json
import logging
import aiosqlite
from datetime import datetime, timezone
from pathlib import Path

from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

SEED_DIR = Path("data/market_seed")


def _get_db():
    settings = get_settings()
    db_path = Path(settings.DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return aiosqlite.connect(db_path)


async def init_market_tables() -> None:
    """Tạo các bảng dữ liệu thị trường nếu chưa tồn tại."""
    async with _get_db() as db:
        # Thống kê thể loại theo năm
        await db.execute("""
            CREATE TABLE IF NOT EXISTS market_genre_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                genre TEXT NOT NULL,
                year INTEGER NOT NULL,
                market_share_pct REAL,
                reader_base_millions_cn REAL,
                reader_base_millions_vn REAL,
                new_works_published_thousands REAL,
                ip_conversion_rate_pct REAL,
                top10pct_revenue_min_ty_vnd REAL,
                top10pct_revenue_max_ty_vnd REAL,
                yoy_growth_pct REAL,
                avg_completion_rate_pct REAL,
                source TEXT,
                region TEXT DEFAULT 'CN+VN',
                created_at TEXT NOT NULL,
                UNIQUE(genre, year)
            )
        """)

        # Benchmark doanh thu theo tier
        await db.execute("""
            CREATE TABLE IF NOT EXISTS market_revenue_benchmarks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                genre TEXT NOT NULL,
                tier TEXT NOT NULL,
                tier_label TEXT,
                revenue_5yr_min_ty_vnd REAL,
                revenue_5yr_max_ty_vnd REAL,
                probability_pct REAL,
                ip_sale_potential_ty_vnd REAL,
                market_saturation_idx REAL,
                competition_level TEXT,
                reader_loyalty_score REAL,
                source TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(genre, tier)
            )
        """)

        # Thống kê nền tảng
        await db.execute("""
            CREATE TABLE IF NOT EXISTS market_platform_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                platform_label TEXT,
                monthly_visits_millions REAL,
                monthly_unique_visitors_millions REAL,
                avg_session_duration_minutes REAL,
                top_genre TEXT,
                top_genre_traffic_pct REAL,
                total_novels_count INTEGER,
                paid_readers_pct REAL,
                period TEXT,
                region TEXT DEFAULT 'VN',
                source TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(platform, period)
            )
        """)

        # Dữ liệu ranking từ crawler
        await db.execute("""
            CREATE TABLE IF NOT EXISTS market_platform_ranks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                genre TEXT,
                novel_title TEXT,
                rank INTEGER,
                monthly_views_millions REAL,
                period TEXT,
                scrape_method TEXT DEFAULT 'unknown',
                crawled_at TEXT NOT NULL
            )
        """)

        # Migration: thêm scrape_method nếu DB cũ chưa có
        async with db.execute("PRAGMA table_info(market_platform_ranks)") as cur:
            cols = [row[1] for row in await cur.fetchall()]
            if "scrape_method" not in cols:
                await db.execute(
                    "ALTER TABLE market_platform_ranks ADD COLUMN scrape_method TEXT DEFAULT 'unknown'"
                )
                logger.info("Migration: added scrape_method column to market_platform_ranks")

        await db.commit()
    logger.info("Market tables initialized.")


async def seed_market_data() -> None:
    """Load dữ liệu tĩnh từ data/market_seed/ vào SQLite."""
    now = datetime.now(timezone.utc).isoformat()

    # ── Genre Stats ───────────────────────────────────────────────────────
    genre_file = SEED_DIR / "genre_stats_2020_2025.json"
    if genre_file.exists():
        data = json.loads(genre_file.read_text(encoding="utf-8"))
        async with _get_db() as db:
            inserted = 0
            for genre_entry in data.get("genre_stats", []):
                genre = genre_entry["genre"]
                for yd in genre_entry.get("yearly_data", []):
                    try:
                        await db.execute("""
                            INSERT OR IGNORE INTO market_genre_stats
                            (genre, year, market_share_pct, reader_base_millions_cn,
                             reader_base_millions_vn, new_works_published_thousands,
                             ip_conversion_rate_pct, top10pct_revenue_min_ty_vnd,
                             top10pct_revenue_max_ty_vnd, yoy_growth_pct,
                             avg_completion_rate_pct, source, created_at)
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """, (
                            genre, yd["year"], yd.get("market_share_pct"),
                            yd.get("reader_base_millions_cn"), yd.get("reader_base_millions_vn"),
                            yd.get("new_works_published_thousands"), yd.get("ip_conversion_rate_pct"),
                            yd.get("top10pct_revenue_min_ty_vnd"), yd.get("top10pct_revenue_max_ty_vnd"),
                            yd.get("yoy_growth_pct"), yd.get("avg_completion_rate_pct"),
                            yd.get("source"), now
                        ))
                        inserted += 1
                    except Exception as e:
                        logger.warning(f"Seed genre_stats skip: {e}")
            await db.commit()
        logger.info(f"Seeded {inserted} genre_stats rows.")

    # ── Revenue Benchmarks ────────────────────────────────────────────────
    rev_file = SEED_DIR / "revenue_benchmarks.json"
    if rev_file.exists():
        data = json.loads(rev_file.read_text(encoding="utf-8"))
        async with _get_db() as db:
            inserted = 0
            for entry in data.get("revenue_benchmarks", []):
                genre = entry["genre"]
                saturation = entry.get("market_saturation_idx")
                competition = entry.get("competition_level")
                loyalty = entry.get("reader_loyalty_score")
                for tier in entry.get("tiers", []):
                    try:
                        await db.execute("""
                            INSERT OR IGNORE INTO market_revenue_benchmarks
                            (genre, tier, tier_label, revenue_5yr_min_ty_vnd,
                             revenue_5yr_max_ty_vnd, probability_pct,
                             ip_sale_potential_ty_vnd, market_saturation_idx,
                             competition_level, reader_loyalty_score, source, created_at)
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                        """, (
                            genre, tier["tier"], tier.get("tier_label"),
                            tier.get("revenue_5yr_min_ty_vnd"), tier.get("revenue_5yr_max_ty_vnd"),
                            tier.get("probability_pct"), tier.get("ip_sale_potential_ty_vnd"),
                            saturation, competition, loyalty,
                            tier.get("source"), now
                        ))
                        inserted += 1
                    except Exception as e:
                        logger.warning(f"Seed revenue_benchmarks skip: {e}")
            await db.commit()
        logger.info(f"Seeded {inserted} revenue_benchmark rows.")

    # ── Platform Stats ──────────────────────────────────────────────────
    plat_file = SEED_DIR / "platform_stats.json"
    if plat_file.exists():
        data = json.loads(plat_file.read_text(encoding="utf-8"))
        async with _get_db() as db:
            inserted = 0
            for p in data.get("vietnam_platforms", []):
                top_genres = p.get("top_genres_by_traffic", [])
                top_genre = top_genres[0]["genre"] if top_genres else None
                top_genre_pct = top_genres[0]["traffic_share_pct"] if top_genres else None
                try:
                    await db.execute("""
                        INSERT OR IGNORE INTO market_platform_stats
                        (platform, platform_label, monthly_visits_millions,
                         monthly_unique_visitors_millions, avg_session_duration_minutes,
                         top_genre, top_genre_traffic_pct, total_novels_count,
                         paid_readers_pct, period, region, source, created_at)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """, (
                        p["platform"], p.get("platform_label"),
                        p.get("monthly_visits_millions"),
                        p.get("monthly_unique_visitors_millions"),
                        p.get("avg_session_duration_minutes"),
                        top_genre, top_genre_pct,
                        p.get("total_novels_count"), p.get("paid_readers_pct"),
                        p.get("period"), "VN", p.get("source"), now
                    ))
                    inserted += 1
                except Exception as e:
                    logger.warning(f"Seed platform_stats skip: {e}")
            await db.commit()
        logger.info(f"Seeded {inserted} platform_stats rows.")


async def query_genre_stats(genre: str) -> list[dict]:
    """Trả về thống kê lịch sử của một thể loại (2020-2025)."""
    async with _get_db() as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM market_genre_stats
            WHERE LOWER(genre) LIKE LOWER(?)
            ORDER BY year ASC
        """, (f"%{genre}%",)) as cursor:
            return [dict(r) for r in await cursor.fetchall()]


async def query_revenue_benchmarks(genre: str) -> list[dict]:
    """Trả về benchmark doanh thu theo thể loại."""
    async with _get_db() as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM market_revenue_benchmarks
            WHERE LOWER(genre) LIKE LOWER(?)
            ORDER BY revenue_5yr_max_ty_vnd DESC
        """, (f"%{genre}%",)) as cursor:
            return [dict(r) for r in await cursor.fetchall()]


async def query_platform_stats(region: str = "VN") -> list[dict]:
    """Trả về thống kê nền tảng."""
    async with _get_db() as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM market_platform_stats
            WHERE region = ?
            ORDER BY monthly_visits_millions DESC
        """, (region,)) as cursor:
            return [dict(r) for r in await cursor.fetchall()]


async def get_market_summary() -> dict:
    """Trả về tóm tắt thị trường tổng hợp."""
    async with _get_db() as db:
        db.row_factory = aiosqlite.Row

        async with db.execute("""
            SELECT genre, year, market_share_pct, yoy_growth_pct,
                   top10pct_revenue_min_ty_vnd, top10pct_revenue_max_ty_vnd,
                   ip_conversion_rate_pct, source
            FROM market_genre_stats
            WHERE year = (SELECT MAX(year) FROM market_genre_stats)
            ORDER BY market_share_pct DESC
        """) as cursor:
            genre_rows = [dict(r) for r in await cursor.fetchall()]

        async with db.execute("""
            SELECT platform, monthly_visits_millions, top_genre, period
            FROM market_platform_stats ORDER BY monthly_visits_millions DESC
        """) as cursor:
            platform_rows = [dict(r) for r in await cursor.fetchall()]

    return {
        "latest_genre_stats": genre_rows,
        "platform_stats": platform_rows,
        "data_as_of": "2024 Q4"
    }
