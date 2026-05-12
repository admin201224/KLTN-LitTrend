import logging
from backend.app.scrapers.jina_adapter import JinaAdapter

logger = logging.getLogger(__name__)

class TruyenFullAdapter(JinaAdapter):
    """
    Adapter đặc tả cho TruyenFull.vn.
    Trong phạm vi PoC, TruyenFullAdapter có thể kế thừa JinaAdapter nhưng 
    cho phép overide các logic bóc tách metadata đặc thù của TruyenFull nếu cần.
    """
    
    async def fetch_metadata(self, url: str) -> dict:
        # Tạm thời dùng chung logic metadata của JinaAdapter, nhưng ghi log riêng
        logger.info(f"[TruyenFullAdapter] Đang fetch metadata cho: {url}")
        return await super().fetch_metadata(url)
