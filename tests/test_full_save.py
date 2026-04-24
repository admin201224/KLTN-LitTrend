"""
Chạy full crawl pipeline và lưu kết quả vào SQLite.
Sau đó hiển thị data đã lưu để xác nhận.
"""
import asyncio
import sys
import io
import sqlite3
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from backend.app.services import market_db
from backend.app.services.market_crawler import run_full_crawl


async def main():
    print("=" * 65)
    print("  LitTrend AI -- Full Crawl & Save Test")
    print("=" * 65)

    # Bước 1: Init DB tables (tạo migration nếu cần)
    print("\n[1] Initializing DB tables (migration)...")
    await market_db.init_market_tables()
    print("    OK")

    # Bước 2: Chạy full crawl pipeline
    print("\n[2] Running full crawl pipeline...")
    result = await run_full_crawl()

    print(f"\n    Dumpling AI  : {'enabled' if result['dumpling_enabled'] else 'disabled'}")
    print(f"    tangthuvien  : {result['tangthuvien_crawled']} novels")
    print(f"    truyenfull   : {result['truyenfull_crawled']} novels")
    print(f"    Saved to DB  : {result['total_saved']} rows")
    print(f"    KB reindexed : {result['market_kb_reindexed']} facts")
    ai = result.get("ai_insights", {})
    if ai:
        print(f"    AI summary   : {ai.get('summary', 'n/a')}")
        print(f"    Top genres   : {ai.get('top_genres', [])}")

    # Bước 3: Xác nhận data trong SQLite
    print("\n[3] Verifying data in SQLite database...")
    db_path = "data/runs.db"
    con = sqlite3.connect(db_path)
    total = con.execute("SELECT COUNT(*) FROM market_platform_ranks").fetchone()[0]
    print(f"    Total rows in market_platform_ranks: {total}")

    rows = con.execute("""
        SELECT platform, rank, genre, novel_title, scrape_method, period, crawled_at
        FROM market_platform_ranks
        ORDER BY crawled_at DESC, rank ASC
        LIMIT 15
    """).fetchall()

    if rows:
        print(f"\n    {'Platform':<17} {'#':>3}  {'Genre':<16} {'Title':<35} {'Method':<20} Period")
        print("    " + "-" * 105)
        for r in rows:
            print(f"    {r[0]:<17} {r[1]:>3}  {str(r[2]):<16} {str(r[3])[:34]:<35} {str(r[4]):<20} {r[5]}")
    else:
        print("    (khong co du lieu nao duoc luu)")
    con.close()

    print(f"\n    Database path: {os.path.abspath(db_path)}")
    print("\n" + "=" * 65)
    print("  Done.")
    print("=" * 65)


if __name__ == "__main__":
    asyncio.run(main())
