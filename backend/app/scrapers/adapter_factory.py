import logging
from urllib.parse import urlparse
from backend.app.scrapers.base_adapter import AbstractScraperAdapter
from backend.app.scrapers.jina_adapter import JinaAdapter
from backend.app.scrapers.truyenfull_adapter import TruyenFullAdapter
from backend.app.scrapers.webnovel_adapter import WebnovelAdapter

logger = logging.getLogger(__name__)

class AdapterFactory:
    """
    Factory Pattern: Tự động chọn Scraper Adapter dựa trên URL domain.
    Giúp hệ thống mở rộng dễ dàng (Scalability) mà không phá vỡ kiến trúc cũ.
    """

    @staticmethod
    def get_adapter(url: str) -> AbstractScraperAdapter:
        domain = urlparse(url).netloc.lower()

        if "truyenfull" in domain:
            logger.info(f"[AdapterFactory] Chọn TruyenFullAdapter cho domain: {domain}")
            return TruyenFullAdapter()
        elif "webnovel.com" in domain:
            logger.info(f"[AdapterFactory] Chọn WebnovelAdapter cho domain: {domain}")
            return WebnovelAdapter()
        else:
            logger.info(f"[AdapterFactory] Không tìm thấy adapter đặc thù, dùng JinaAdapter cho domain: {domain}")
            return JinaAdapter()
