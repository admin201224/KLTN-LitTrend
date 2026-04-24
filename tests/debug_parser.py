"""
Debug: Test parser với content thực tế từ Firecrawl và Jina.
"""
import asyncio
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from backend.app.services.market_crawler import (
    _scrape_with_firecrawl,
    _scrape_with_jina,
    _parse_rankings_from_markdown,
)


async def main():
    url = "https://truyenfull.vn/danh-sach/truyen-hot/"
    platform = "truyenfull.vn"

    print("=== Test Firecrawl Parser ===")
    fc = await _scrape_with_firecrawl(url)
    if fc:
        results = _parse_rankings_from_markdown(fc, platform)
        print(f"  Extracted: {len(results)} novels")
        for r in results[:20]:
            print(f"  #{r['rank']:>2}  [{r['genre']:<16}]  {r['novel_title']}")
    else:
        print("  Firecrawl FAILED")

    print("\n=== Test Jina Parser ===")
    jina = await _scrape_with_jina(url)
    if jina:
        results = _parse_rankings_from_markdown(jina, platform)
        print(f"  Extracted: {len(results)} novels")
        for r in results[:20]:
            print(f"  #{r['rank']:>2}  [{r['genre']:<16}]  {r['novel_title']}")
    else:
        print("  Jina FAILED")


if __name__ == "__main__":
    asyncio.run(main())
