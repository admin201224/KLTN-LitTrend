from abc import ABC, abstractmethod

class AbstractScraperAdapter(ABC):
    """
    Interface chung cho các nguồn thu thập dữ liệu văn học mạng.
    (Design Pattern: Adapter)
    """

    @abstractmethod
    async def fetch_text(self, url: str) -> str:
        """
        Lấy nội dung raw text/markdown từ URL.
        """
        pass

    @abstractmethod
    async def fetch_metadata(self, url: str) -> dict:
        """
        Lấy metadata (title, cover_image, author, etc.) từ URL.
        Returns:
            dict: {"title": str, "cover_image": str, ...}
        """
        pass
