import asyncio
import logging
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup
from backend.app.scrapers.base_adapter import AbstractScraperAdapter
from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

class JinaAdapter(AbstractScraperAdapter):
    """
    Sử dụng Jina AI Reader để bypass anti-bot, trả về dạng markdown.
    Phù hợp cho hầu hết các trang web tiếng Việt chưa cần luồng phức tạp.
    """

    async def fetch_text(self, url: str) -> str:
        jina_url = f"https://r.jina.ai/{url}"
        settings = get_settings()
        headers = {
            "Accept": "text/plain",
            "X-Return-Format": "markdown",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        if settings.JINA_API_KEY:
            headers["Authorization"] = f"Bearer {settings.JINA_API_KEY}"
        
        max_retries = 3
        fetched_text = None

        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(follow_redirects=True, verify=False) as client:
                    response = await client.get(jina_url, headers=headers, timeout=30.0)
                    if response.status_code == 200:
                        fetched_text = response.text
                        break
                    elif response.status_code in [429, 422]:
                        wait_time = 2 ** attempt
                        logger.warning(f"[JinaAdapter] HTTP {response.status_code}. Thử lại sau {wait_time}s...")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"[JinaAdapter] Lỗi mạng HTTP {response.status_code}")
                        break
            except Exception as e:
                wait_time = 2 ** attempt
                if attempt == max_retries - 1:
                    logger.error(f"[JinaAdapter] Lỗi hoàn toàn sau {max_retries} lần thử: {e}")
                else:
                    logger.warning(f"[JinaAdapter] Lỗi {e}, thử lại sau {wait_time}s...")
                    await asyncio.sleep(wait_time)

        if not fetched_text:
            return ""

        lines = (line.strip() for line in fetched_text.splitlines())
        return '\\n'.join(line for line in lines if line)

    async def fetch_metadata(self, url: str) -> dict:
        result = {"cover_image": "", "title": "", "description": "", "site_name": ""}
        try:
            headers = {"User-Agent": "Mozilla/5.0 (compatible; LitTrendAI/1.0)", "Accept-Language": "vi-VN"}
            async with httpx.AsyncClient(follow_redirects=True, verify=False, timeout=10.0) as client:
                resp = await client.get(url, headers=headers)
                resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "lxml")

            og_image = soup.find("meta", property="og:image")
            og_title = soup.find("meta", property="og:title")
            og_desc  = soup.find("meta", property="og:description")
            og_site  = soup.find("meta", property="og:site_name")

            if og_image and og_image.get("content"):
                img_url = og_image["content"].strip()
                if img_url.startswith("//"): img_url = "https:" + img_url
                elif img_url.startswith("/"):
                    parsed = urlparse(url)
                    img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
                result["cover_image"] = img_url

            if og_title and og_title.get("content"):
                result["title"] = og_title["content"].strip()
            elif soup.title:
                result["title"] = soup.title.string.strip() if soup.title.string else ""

            if og_desc and og_desc.get("content"):
                result["description"] = og_desc["content"].strip()[:200]

            if og_site and og_site.get("content"):
                result["site_name"] = og_site["content"].strip()
            else:
                result["site_name"] = urlparse(url).netloc

            if not result["cover_image"]:
                for img in soup.find_all("img", src=True):
                    src = img.get("src", "")
                    width = img.get("width", "0")
                    try:
                        width_px = int(str(width).strip() or "0")
                    except (ValueError, TypeError):
                        width_px = 999
                    if src and width_px > 80:
                        if src.startswith("//"): src = "https:" + src
                        elif src.startswith("/"):
                            parsed = urlparse(url)
                            src = f"{parsed.scheme}://{parsed.netloc}{src}"
                        if src.startswith("http"):
                            result["cover_image"] = src
                            break

        except Exception as e:
            logger.warning(f"[JinaAdapter] fetch_metadata failed for {url}: {e}")

        return result
