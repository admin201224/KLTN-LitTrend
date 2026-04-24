"""
Debug: In raw content từ Firecrawl và Jina để xem format thực tế.
"""
import asyncio
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from backend.app.services.market_crawler import _scrape_with_firecrawl, _scrape_with_jina


async def main():
    url = "https://truyenfull.vn/danh-sach/truyen-hot/"

    print("=== Firecrawl content (first 3000 chars) ===")
    fc = await _scrape_with_firecrawl(url)
    if fc:
        print(fc[:3000])
    else:
        print("FAILED")

    print("\n\n=== Jina content (first 3000 chars) ===")
    jina = await _scrape_with_jina(url)
    if jina:
        print(jina[:3000])
    else:
        print("FAILED")


if __name__ == "__main__":
    asyncio.run(main())
