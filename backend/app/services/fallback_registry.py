import json
import logging
from pathlib import Path
from typing import Any, Dict
from backend.app.services.fallback_interface import MockDataProvider
from backend.app.graph.schemas import AnalysisResult, ForecastResult

logger = logging.getLogger(__name__)

MOCK_DIR = Path("data/mock")

class AnalyzerMockProvider(MockDataProvider):
    """Cung cấp mock data cho Analyzer Agent khi LLM API thất bại."""
    def get_fallback(self, context: Dict[str, Any] = None) -> AnalysisResult:
        try:
            with open(MOCK_DIR / "analyzer_default.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            return AnalysisResult(**data)
        except Exception as e:
            logger.error(f"Lỗi khi đọc file mock analyzer: {e}")
            return AnalysisResult(
                genre="Unknown",
                sentiment_scores={"joy": 0.5, "tension": 0.5, "melancholy": 0.5, "hope": 0.5, "fear": 0.5},
                themes=["Fallback"],
                writing_style="Default fallback style due to API error.",
                low_confidence=True
            )

class ForecasterMockProvider(MockDataProvider):
    """Cung cấp mock data cho Forecaster Agent khi LLM API thất bại."""
    def get_fallback(self, context: Dict[str, Any] = None) -> ForecastResult:
        try:
            with open(MOCK_DIR / "forecaster_default.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            return ForecastResult(**data)
        except Exception as e:
            logger.error(f"Lỗi khi đọc file mock forecaster: {e}")
            return ForecastResult(
                scenarios=[
                    {"label": "Cơ Sở", "revenue_potential": "Trung bình", "confidence": 0.5, "rationale": "Fallback", "projections": [1.0, 1.0, 1.0, 1.0, 1.0]},
                    {"label": "Lạc Quan", "revenue_potential": "Cao", "confidence": 0.5, "rationale": "Fallback", "projections": [1.2, 1.2, 1.2, 1.2, 1.2]},
                    {"label": "Bi Quan", "revenue_potential": "Thấp", "confidence": 0.5, "rationale": "Fallback", "projections": [0.8, 0.8, 0.8, 0.8, 0.8]}
                ],
                findings=["Fallback findings"],
                recommendations=["Fallback recommendations"],
                ip_score=5.0,
                market_fit="Unknown",
                yoy_growth_estimate=0.0,
                suggested_works=[],
                data_sources=["LitTrend AI Fallback"],
                market_context_used=False
            )

class ScraperMockProvider(MockDataProvider):
    """Cung cấp mock data cho Scraper Agent khi thu thập thất bại hoặc bị chặn."""
    def get_fallback(self, context: Dict[str, Any] = None) -> str:
        url = context.get("url", "") if context else ""
        if "ta-o-tu-tien-gioi" in url or "demo" in url:
            try:
                with open(MOCK_DIR / "scraper_demo.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                mock_markdown = f"# {data['story_info']['title']}\\n\\n"
                mock_markdown += f"**Tác giả:** {data['story_info']['author']}\\n"
                mock_markdown += f"**Thể loại:** {data['story_info']['genre']}, {', '.join(data['story_info']['sub_genres'])}\\n\\n"
                mock_markdown += "## Diễn biến chính (50 chương)\\n"
                for chap in data['chapters_metadata']:
                    mock_markdown += f"- Ch. {chap['range']}: {', '.join(chap['main_events'])} (Pacing: {chap['pacing']}, Sentiment: {chap['sentiment_score']})\\n"
                mock_markdown += "\\n## Phân tích Bình luận\\n"
                for comment in data['comments_analysis']['sample_comments']:
                    mock_markdown += f"> {comment}\\n"
                mock_markdown += "\\n" * 10
                return mock_markdown
            except Exception as e:
                logger.error(f"Lỗi khi đọc file mock scraper_demo: {e}")
        return "# Dữ liệu giả định (Fallback)\\n\\nTruyện không truy cập được do lỗi mạng hoặc chặn bot."

class FallbackRegistry:
    """Quản lý các mock providers."""
    _providers = {
        "analyzer": AnalyzerMockProvider(),
        "forecaster": ForecasterMockProvider(),
        "scraper": ScraperMockProvider()
    }

    @classmethod
    def get_provider(cls, agent_name: str) -> MockDataProvider:
        provider = cls._providers.get(agent_name)
        if not provider:
            raise ValueError(f"Không tìm thấy Mock Provider cho agent: {agent_name}")
        return provider

fallback_registry = FallbackRegistry()
