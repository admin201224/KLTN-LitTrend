"""Check where crawled data is stored."""
import sqlite3
import os

db = "data/runs.db"
if not os.path.exists(db):
    print(f"DB chua ton tai: {db}")
else:
    con = sqlite3.connect(db)
    tables = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    print(f"=== SQLite Database: {os.path.abspath(db)} ===")
    print(f"    Size: {os.path.getsize(db) / 1024:.1f} KB\n")
    for (t,) in tables:
        count = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  [{count:>6} rows]  {t}")

    print("\n=== 10 ban ghi moi nhat trong market_platform_ranks ===")
    try:
        rows = con.execute("""
            SELECT platform, genre, novel_title, rank, period, scrape_method, crawled_at
            FROM market_platform_ranks
            ORDER BY crawled_at DESC LIMIT 10
        """).fetchall()
        if rows:
            for r in rows:
                print(f"  {r[0]:<15} | #{r[3]:02d} | {str(r[1]):<15} | {str(r[2])[:35]:<35} | {r[5]}")
        else:
            print("  (chua co du lieu crawl nao duoc luu)")
    except Exception as e:
        print(f"  Table market_platform_ranks: {e}")
    con.close()
