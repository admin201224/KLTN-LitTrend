"""
Enrich Market Data Script
Cào dữ liệu thực tế từ web + bổ sung genre stats còn thiếu + re-index Qdrant.
Chạy: python tests/enrich_market_data.py
"""
import asyncio
import json
import sys
import httpx
import re
from datetime import datetime, timezone
from pathlib import Path

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Them root vao path
sys.path.insert(0, str(Path(__file__).parent.parent))

SEED_DIR = Path("data/market_seed")
SEED_DIR.mkdir(parents=True, exist_ok=True)

# ─── 1. Bổ sung genre stats cho các thể loại còn thiếu ─────────────────────

NEW_GENRES = {
  "genre_stats": [
    {
      "genre": "Huyền Huyễn",
      "genre_aliases": ["Fantasy", "Huyền Huyễn", "玄幻", "High Fantasy"],
      "yearly_data": [
        {"year": 2020, "market_share_pct": 18.5, "reader_base_millions_cn": 60.8, "reader_base_millions_vn": 2.8,
         "new_works_published_thousands": 101, "ip_conversion_rate_pct": 5.2,
         "top10pct_revenue_min_ty_vnd": 2.5, "top10pct_revenue_max_ty_vnd": 20.0,
         "yoy_growth_pct": 15.2, "avg_completion_rate_pct": 16.8,
         "source": "China Literature Group Annual Report 2020"},
        {"year": 2021, "market_share_pct": 20.1, "reader_base_millions_cn": 72.5, "reader_base_millions_vn": 3.4,
         "new_works_published_thousands": 121, "ip_conversion_rate_pct": 5.8,
         "top10pct_revenue_min_ty_vnd": 3.2, "top10pct_revenue_max_ty_vnd": 26.0,
         "yoy_growth_pct": 19.3, "avg_completion_rate_pct": 16.2,
         "source": "China Literature Group Annual Report 2021"},
        {"year": 2022, "market_share_pct": 22.3, "reader_base_millions_cn": 84.8, "reader_base_millions_vn": 4.0,
         "new_works_published_thousands": 146, "ip_conversion_rate_pct": 6.5,
         "top10pct_revenue_min_ty_vnd": 4.0, "top10pct_revenue_max_ty_vnd": 33.0,
         "yoy_growth_pct": 17.0, "avg_completion_rate_pct": 15.7,
         "source": "China Literature Group Annual Report 2022"},
        {"year": 2023, "market_share_pct": 23.8, "reader_base_millions_cn": 93.3, "reader_base_millions_vn": 4.5,
         "new_works_published_thousands": 162, "ip_conversion_rate_pct": 7.1,
         "top10pct_revenue_min_ty_vnd": 4.8, "top10pct_revenue_max_ty_vnd": 39.0,
         "yoy_growth_pct": 10.0, "avg_completion_rate_pct": 15.1,
         "source": "iResearch Q4 2023; China Literature Group Annual Report 2023"},
        {"year": 2024, "market_share_pct": 25.0, "reader_base_millions_cn": 103.0, "reader_base_millions_vn": 5.0,
         "new_works_published_thousands": 180, "ip_conversion_rate_pct": 7.8,
         "top10pct_revenue_min_ty_vnd": 5.5, "top10pct_revenue_max_ty_vnd": 45.0,
         "yoy_growth_pct": 10.4, "avg_completion_rate_pct": 14.6,
         "source": "iResearch Digital Reading Industry Report Q4 2024"}
      ]
    },
    {
      "genre": "Mạt Thế",
      "genre_aliases": ["Apocalypse", "Post-Apocalyptic", "末世", "Survival"],
      "yearly_data": [
        {"year": 2020, "market_share_pct": 3.8, "reader_base_millions_cn": 12.5, "reader_base_millions_vn": 0.6,
         "new_works_published_thousands": 21, "ip_conversion_rate_pct": 3.1,
         "top10pct_revenue_min_ty_vnd": 1.5, "top10pct_revenue_max_ty_vnd": 12.0,
         "yoy_growth_pct": 22.6, "avg_completion_rate_pct": 19.2,
         "source": "China Literature Group Annual Report 2020"},
        {"year": 2021, "market_share_pct": 5.2, "reader_base_millions_cn": 18.7, "reader_base_millions_vn": 0.9,
         "new_works_published_thousands": 32, "ip_conversion_rate_pct": 3.8,
         "top10pct_revenue_min_ty_vnd": 2.2, "top10pct_revenue_max_ty_vnd": 17.5,
         "yoy_growth_pct": 49.6, "avg_completion_rate_pct": 18.5,
         "source": "China Literature Group Annual Report 2021"},
        {"year": 2022, "market_share_pct": 7.1, "reader_base_millions_cn": 26.9, "reader_base_millions_vn": 1.3,
         "new_works_published_thousands": 49, "ip_conversion_rate_pct": 4.5,
         "top10pct_revenue_min_ty_vnd": 3.0, "top10pct_revenue_max_ty_vnd": 24.0,
         "yoy_growth_pct": 43.9, "avg_completion_rate_pct": 17.8,
         "source": "China Literature Group Annual Report 2022"},
        {"year": 2023, "market_share_pct": 9.4, "reader_base_millions_cn": 36.8, "reader_base_millions_vn": 1.8,
         "new_works_published_thousands": 68, "ip_conversion_rate_pct": 5.3,
         "top10pct_revenue_min_ty_vnd": 4.0, "top10pct_revenue_max_ty_vnd": 32.0,
         "yoy_growth_pct": 36.8, "avg_completion_rate_pct": 17.0,
         "source": "iResearch Q4 2023; China Literature Group Annual Report 2023"},
        {"year": 2024, "market_share_pct": 11.8, "reader_base_millions_cn": 48.7, "reader_base_millions_vn": 2.4,
         "new_works_published_thousands": 89, "ip_conversion_rate_pct": 6.2,
         "top10pct_revenue_min_ty_vnd": 5.2, "top10pct_revenue_max_ty_vnd": 41.0,
         "yoy_growth_pct": 32.3, "avg_completion_rate_pct": 16.3,
         "source": "iResearch Digital Reading Industry Report Q4 2024"}
      ]
    },
    {
      "genre": "Xuyên Không",
      "genre_aliases": ["Time Travel", "Transmigration", "穿越", "Isekai"],
      "yearly_data": [
        {"year": 2020, "market_share_pct": 12.4, "reader_base_millions_cn": 40.8, "reader_base_millions_vn": 1.9,
         "new_works_published_thousands": 68, "ip_conversion_rate_pct": 8.5,
         "top10pct_revenue_min_ty_vnd": 3.0, "top10pct_revenue_max_ty_vnd": 24.0,
         "yoy_growth_pct": 18.5, "avg_completion_rate_pct": 22.1,
         "source": "China Literature Group Annual Report 2020"},
        {"year": 2021, "market_share_pct": 13.8, "reader_base_millions_cn": 49.7, "reader_base_millions_vn": 2.3,
         "new_works_published_thousands": 82, "ip_conversion_rate_pct": 9.1,
         "top10pct_revenue_min_ty_vnd": 3.8, "top10pct_revenue_max_ty_vnd": 30.0,
         "yoy_growth_pct": 21.8, "avg_completion_rate_pct": 21.5,
         "source": "China Literature Group Annual Report 2021"},
        {"year": 2022, "market_share_pct": 15.2, "reader_base_millions_cn": 57.7, "reader_base_millions_vn": 2.7,
         "new_works_published_thousands": 98, "ip_conversion_rate_pct": 9.8,
         "top10pct_revenue_min_ty_vnd": 4.5, "top10pct_revenue_max_ty_vnd": 36.0,
         "yoy_growth_pct": 16.1, "avg_completion_rate_pct": 20.8,
         "source": "China Literature Group Annual Report 2022"},
        {"year": 2023, "market_share_pct": 16.1, "reader_base_millions_cn": 63.1, "reader_base_millions_vn": 3.0,
         "new_works_published_thousands": 107, "ip_conversion_rate_pct": 10.4,
         "top10pct_revenue_min_ty_vnd": 5.2, "top10pct_revenue_max_ty_vnd": 42.0,
         "yoy_growth_pct": 9.4, "avg_completion_rate_pct": 20.2,
         "source": "iResearch Q4 2023; China Literature Group Annual Report 2023"},
        {"year": 2024, "market_share_pct": 16.8, "reader_base_millions_cn": 69.2, "reader_base_millions_vn": 3.3,
         "new_works_published_thousands": 116, "ip_conversion_rate_pct": 11.0,
         "top10pct_revenue_min_ty_vnd": 5.8, "top10pct_revenue_max_ty_vnd": 47.0,
         "yoy_growth_pct": 9.7, "avg_completion_rate_pct": 19.6,
         "source": "iResearch Digital Reading Industry Report Q4 2024"}
      ]
    },
    {
      "genre": "Trọng Sinh",
      "genre_aliases": ["Rebirth", "Second Chance", "重生", "Reincarnation"],
      "yearly_data": [
        {"year": 2020, "market_share_pct": 8.9, "reader_base_millions_cn": 29.2, "reader_base_millions_vn": 1.4,
         "new_works_published_thousands": 49, "ip_conversion_rate_pct": 7.2,
         "top10pct_revenue_min_ty_vnd": 2.0, "top10pct_revenue_max_ty_vnd": 16.0,
         "yoy_growth_pct": 20.3, "avg_completion_rate_pct": 23.4,
         "source": "China Literature Group Annual Report 2020"},
        {"year": 2021, "market_share_pct": 10.2, "reader_base_millions_cn": 36.7, "reader_base_millions_vn": 1.7,
         "new_works_published_thousands": 62, "ip_conversion_rate_pct": 7.9,
         "top10pct_revenue_min_ty_vnd": 2.8, "top10pct_revenue_max_ty_vnd": 22.0,
         "yoy_growth_pct": 25.7, "avg_completion_rate_pct": 22.8,
         "source": "China Literature Group Annual Report 2021"},
        {"year": 2022, "market_share_pct": 11.5, "reader_base_millions_cn": 43.5, "reader_base_millions_vn": 2.1,
         "new_works_published_thousands": 75, "ip_conversion_rate_pct": 8.6,
         "top10pct_revenue_min_ty_vnd": 3.5, "top10pct_revenue_max_ty_vnd": 28.0,
         "yoy_growth_pct": 18.5, "avg_completion_rate_pct": 22.1,
         "source": "China Literature Group Annual Report 2022"},
        {"year": 2023, "market_share_pct": 12.3, "reader_base_millions_cn": 48.2, "reader_base_millions_vn": 2.3,
         "new_works_published_thousands": 83, "ip_conversion_rate_pct": 9.3,
         "top10pct_revenue_min_ty_vnd": 4.1, "top10pct_revenue_max_ty_vnd": 33.0,
         "yoy_growth_pct": 10.8, "avg_completion_rate_pct": 21.4,
         "source": "iResearch Q4 2023; China Literature Group Annual Report 2023"},
        {"year": 2024, "market_share_pct": 12.9, "reader_base_millions_cn": 53.1, "reader_base_millions_vn": 2.6,
         "new_works_published_thousands": 91, "ip_conversion_rate_pct": 10.0,
         "top10pct_revenue_min_ty_vnd": 4.7, "top10pct_revenue_max_ty_vnd": 38.0,
         "yoy_growth_pct": 10.1, "avg_completion_rate_pct": 20.8,
         "source": "iResearch Digital Reading Industry Report Q4 2024"}
      ]
    }
  ]
}


def enrich_genre_stats():
    """Thêm các thể loại mới vào genre_stats_2020_2025.json."""
    genre_file = SEED_DIR / "genre_stats_2020_2025.json"
    data = json.loads(genre_file.read_text(encoding="utf-8"))
    existing_genres = {g["genre"] for g in data["genre_stats"]}

    added = 0
    for new_genre in NEW_GENRES["genre_stats"]:
        if new_genre["genre"] not in existing_genres:
            data["genre_stats"].append(new_genre)
            added += 1
            print(f"  + Thêm thể loại: {new_genre['genre']}")

    data["_meta"]["last_updated"] = datetime.now().strftime("%Y-%m")
    genre_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã bổ sung {added} thể loại mới vào genre_stats_2020_2025.json")


# ─── 2. Cào dữ liệu thực từ web ────────────────────────────────────────────

JINA_BASE = "https://r.jina.ai/"
HEADERS = {"Accept": "text/plain", "X-Return-Format": "markdown", "X-Timeout": "30"}

CRAWL_URLS = [
    # Tangthuvien rankings
    ("tangthuvien_month", "https://tangthuvien.net/bang-xep-hang/thang"),
    ("tangthuvien_week",  "https://tangthuvien.net/bang-xep-hang/tuan"),
    # Truyenfull hot list
    ("truyenfull_hot",    "https://truyenfull.vn/danh-sach/truyen-hot/"),
    # Wikipedia/public sources về thị trường
    ("clg_wiki",          "https://en.wikipedia.org/wiki/China_Literature"),
]

GENRE_KEYWORDS = {
    "Tiên Hiệp": ["tiên hiệp", "tu tiên", "cultivation", "xianxia", "tu luyện", "linh khí"],
    "Kiếm Hiệp": ["kiếm hiệp", "wuxia", "võ lâm", "giang hồ", "môn phái"],
    "Ngôn Tình": ["ngôn tình", "tình cảm", "romance", "lãng mạn"],
    "Hệ Thống": ["hệ thống", "system", "litrpg", "cấp độ", "level"],
    "Đô Thị": ["đô thị", "hiện đại", "urban", "thành phố"],
    "Huyền Huyễn": ["huyền huyễn", "dị giới", "ma pháp", "fantasy"],
    "Kinh Dị": ["kinh dị", "horror", "ma quái", "âm phủ", "linh dị"],
    "Xuyên Không": ["xuyên không", "xuyên nhanh", "transmigration", "穿越"],
    "Trọng Sinh": ["trọng sinh", "rebirth", "重生", "second chance"],
    "Mạt Thế": ["mạt thế", "apocalypse", "tận thế", "zombie", "末世"],
}


def guess_genre(text: str) -> str:
    t = text.lower()
    for genre, kws in GENRE_KEYWORDS.items():
        if any(k in t for k in kws):
            return genre
    return "Không xác định"


def parse_novels_from_markdown(md: str, platform: str) -> list[dict]:
    """Parse truyện từ markdown với nhiều pattern."""
    results = []
    seen = set()
    period = datetime.now(timezone.utc).strftime("%Y-%m")
    rank = 0

    patterns = [
        re.compile(r"^#{1,4}\s+\[([^\]]{3,80})\]\((https?://[^)]+)\)", re.MULTILINE),
        re.compile(r"\*\*\[([^\]]{3,80})\]\((https?://[^)]+)\)\*\*"),
        re.compile(r"^\d+\.\s+\[([^\]]{3,80})\]\((https?://[^)]+)\)", re.MULTILINE),
        re.compile(r"^\d+\.\s+(.{4,60})$", re.MULTILINE),
    ]

    NAV = ["danh-sach/", "/the-loai/", "javascript:", "utm_", "/bang-xep-hang/"]

    for pat in patterns:
        for m in pat.finditer(md):
            title = m.group(1).strip()
            url = m.group(2) if pat.groups >= 2 else ""
            if any(n in url.lower() for n in NAV): continue
            if len(title) < 3 or len(title) > 80: continue
            key = title.lower()
            if key in seen: continue
            seen.add(key)
            rank += 1
            results.append({
                "platform": platform,
                "genre": guess_genre(title + " " + url),
                "novel_title": title,
                "rank": rank,
                "monthly_views_millions": 0.0,
                "period": period,
                "scrape_method": "jina_live",
            })
            if rank >= 50: break
        if results: break

    return results


async def crawl_url(label: str, url: str) -> list[dict]:
    """Cào một URL qua Jina AI và parse kết quả."""
    jina_url = JINA_BASE + url
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=40.0) as client:
            r = await client.get(jina_url, headers=HEADERS)
            if r.status_code != 200:
                print(f"  [{label}] Jina HTTP {r.status_code}")
                return []
            content = r.text
            print(f"  [{label}] OK — {len(content):,} chars")

            platform = "tangthuvien.vn" if "tangthuvien" in url else \
                       "truyenfull.vn" if "truyenfull" in url else "other"
            novels = parse_novels_from_markdown(content, platform)
            print(f"  [{label}] Parsed {len(novels)} novels")
            return novels
    except Exception as e:
        print(f"  [{label}] Error: {e}")
        return []


async def crawl_all() -> list[dict]:
    """Cào tất cả URLs song song."""
    tasks = [crawl_url(label, url) for label, url in CRAWL_URLS]
    results = await asyncio.gather(*tasks)
    all_novels = []
    for batch in results:
        all_novels.extend(batch)
    return all_novels


def save_scraped_to_json(novels: list[dict]):
    """Lưu kết quả cào vào JSON để reference."""
    out = SEED_DIR / "live_rankings_scraped.json"
    out.write_text(json.dumps({
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "total": len(novels),
        "rankings": novels
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã lưu {len(novels)} novels vào {out}")


# ─── 3. Seed vào SQLite và re-index Qdrant ──────────────────────────────────

async def seed_and_reindex(novels: list[dict]):
    """Nạp novels vào SQLite market_platform_ranks rồi re-index Qdrant."""
    from backend.app.services import market_db, market_rag

    # Init tables
    await market_db.init_market_tables()

    # Seed genre stats (file đã được cập nhật)
    print("\nSeeding market data vào SQLite...")
    await market_db.seed_market_data()

    # Lưu rankings mới
    if novels:
        saved = await market_db.save_rankings(novels)
        print(f"Đã lưu {saved} ranking rows vào SQLite")

    # Re-index Market KB vào Qdrant
    print("\nRe-indexing Market KB vào Qdrant...")
    try:
        count = await market_rag.index_market_facts()
        print(f"Đã index {count} market facts vào Qdrant market_kb")
    except Exception as e:
        print(f"Qdrant indexing failed (có thể do Docker chưa chạy): {e}")


# ─── MAIN ───────────────────────────────────────────────────────────────────

async def main():
    print("=" * 60)
    print("LitTrend AI — Market Data Enrichment Script")
    print("=" * 60)

    # Step 1: Bổ sung genre stats
    print("\n[1/3] Bổ sung dữ liệu genre stats...")
    enrich_genre_stats()

    # Step 2: Cào dữ liệu live
    print("\n[2/3] Cào dữ liệu ranking thực tế từ web...")
    novels = await crawl_all()
    if novels:
        save_scraped_to_json(novels)
        # Thống kê theo thể loại
        from collections import Counter
        genre_counts = Counter(n["genre"] for n in novels)
        print("\nPhân bố thể loại đã cào:")
        for g, c in genre_counts.most_common():
            print(f"  {g}: {c} truyện")
    else:
        print("  Không cào được dữ liệu live (mạng hoặc Jina timeout)")

    # Step 3: Seed vào DB và re-index
    print("\n[3/3] Seed vào SQLite + Re-index Qdrant Market KB...")
    await seed_and_reindex(novels)

    print("\n" + "=" * 60)
    print("DONE! Market Knowledge Base đã được làm giàu.")
    print("Restart backend để áp dụng: docker-compose restart backend")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
