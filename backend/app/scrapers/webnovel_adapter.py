from backend.app.scrapers.base_adapter import AbstractScraperAdapter

class WebnovelAdapter(AbstractScraperAdapter):
    """
    Adapter cho Webnovel.com (Thị trường quốc tế).
    Được thiết kế dưới dạng stub để chứng minh khả năng Scalability trong luận văn.
    """

    async def fetch_text(self, url: str) -> str:
        # Ở môi trường production thực tế, chỗ này sẽ tích hợp Puppeteer/Playwright
        # hoặc gọi B2B API của Webnovel vì họ có bảo vệ chống bot rất mạnh.
        raise NotImplementedError("Webnovel scraping chưa được kích hoạt trong phiên bản PoC hiện tại.")

    async def fetch_metadata(self, url: str) -> dict:
        raise NotImplementedError("Webnovel metadata extraction chưa được kích hoạt.")
