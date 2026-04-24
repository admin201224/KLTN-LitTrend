"""
Test trực tiếp từng scraper riêng lẻ để xác nhận Jina key + Firecrawl key hoạt động.
"""
import asyncio
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from backend.app.core.config import get_settings
from backend.app.services.market_crawler import (
    _scrape_with_firecrawl,
    _scrape_with_jina,
    _scrape_with_dumpling,
)


async def test_scraper(name: str, coro):
    print(f"\n{'─'*55}")
    print(f"  Testing: {name}")
    print(f"{'─'*55}")
    content = await coro
    if content:
        print(f"  ✅ SUCCESS — {len(content):,} chars received")
        # In 3 dòng đầu để xem nội dung
        lines = [l for l in content.splitlines() if l.strip()][:5]
        for l in lines:
            print(f"     {l[:80]}")
    else:
        print(f"  ❌ FAILED — returned None")
    return content


async def main():
    settings = get_settings()
    url = "https://truyenfull.vn/danh-sach/truyen-hot/"

    print("=" * 55)
    print("  Scraper Key Status")
    print("=" * 55)
    print(f"  DUMPLING  : {'[SET]' if settings.DUMPLING_API_KEY else '[NOT SET]'}")
    print(f"  FIRECRAWL : {'[SET] ' + settings.FIRECRAWL_API_KEY[:12] + '...' if settings.FIRECRAWL_API_KEY else '[NOT SET]'}")
    print(f"  JINA      : {'[SET] ' + settings.JINA_API_KEY[:12] + '...' if settings.JINA_API_KEY else '[NOT SET]'}")
    print(f"\n  Target URL: {url}")

    # Test từng scraper tuần tự
    results = {}

    results["firecrawl"] = await test_scraper(
        "Firecrawl (fc-...)",
        _scrape_with_firecrawl(url)
    )

    results["jina"] = await test_scraper(
        "Jina AI (jina_...)",
        _scrape_with_jina(url)
    )

    # Tổng kết
    print(f"\n{'='*55}")
    print("  Summary")
    print(f"{'='*55}")
    for name, content in results.items():
        status = f"✅ {len(content):,} chars" if content else "❌ failed"
        print(f"  {name:<15}: {status}")

    winner = next((k for k, v in results.items() if v), None)
    if winner:
        print(f"\n  → Active scraper: {winner.upper()} sẽ được dùng cho crawl ✅")
    else:
        print("\n  → Tất cả scrapers thất bại với URL này ❌")

    print("=" * 55)


if __name__ == "__main__":
    asyncio.run(main())
