"""Quick integration test for market crawler + AI enrichment."""
import asyncio
import sys
import io

# Force UTF-8 output on Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from backend.app.services.market_crawler import (
    crawl_tangthuvien_rankings,
    crawl_truyenfull_rankings,
    _ai_enrich_crawled_data,
)


async def main():
    print("=" * 60)
    print("  LitTrend AI -- Crawl Integration Test")
    print("=" * 60)

    # Test 1: tangthuvien.vn
    print("\n[1] Crawling tangthuvien.vn ...")
    ttv = await crawl_tangthuvien_rankings()
    print(f"    -> {len(ttv)} novels crawled")
    for r in ttv[:5]:
        print(f"       #{r['rank']:02d} | {r['novel_title'][:38]:<38} | {r['genre']:<14} | {r['scrape_method']}")

    # Test 2: truyenfull.vn
    print("\n[2] Crawling truyenfull.vn ...")
    tf = await crawl_truyenfull_rankings()
    print(f"    -> {len(tf)} novels crawled")
    for r in tf[:5]:
        print(f"       #{r['rank']:02d} | {r['novel_title'][:38]:<38} | {r['genre']:<14} | {r['scrape_method']}")

    # Test 3: AI Enrichment
    all_data = ttv + tf
    print(f"\n[3] Running AI enrichment on {len(all_data)} novels ...")
    if all_data:
        insights = await _ai_enrich_crawled_data(all_data)
        if insights:
            print(f"    Summary    : {insights.get('summary', 'n/a')}")
            print(f"    Top genres : {insights.get('top_genres', [])}")
            print(f"    Notable    : {insights.get('notable_novels', [])}")
            print(f"    Insight    : {insights.get('market_insight', 'n/a')}")
            print(f"    Quality    : {insights.get('data_quality_pct', 'n/a')}%")
            print(f"    Model      : {insights.get('model_used', 'n/a')}")
        else:
            print("    AI enrichment skipped (no GOOGLE_API_KEY or no data).")
    else:
        print("    Skipped -- no crawl data.")

    print("\n" + "=" * 60)
    print("  Test complete.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
