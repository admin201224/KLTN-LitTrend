from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    OPENAI_API_KEY: str | None = None
    GOOGLE_API_KEY: str | None = None
    LANGSMITH_API_KEY: str | None = None
    LANGCHAIN_PROJECT: str = "littrend-ai"
    QDRANT_URL: str
    FRONTIER_LLM_MODEL: str = "gemini-2.5-pro"
    SLM_MODEL: str = "gemini-2.5-flash"
    DB_PATH: str = "data/runs.db"
    # Dumpling AI — web scraping API (https://app.dumplingai.com)
    DUMPLING_API_KEY: str | None = None
    # Firecrawl — JS rendering scraper (https://www.firecrawl.dev)
    FIRECRAWL_API_KEY: str | None = None
    # Jina AI Reader — scraping miễn phí (https://jina.ai)
    # Không cần key, nhưng set key để tăng rate limit 20 → 200 req/phút
    JINA_API_KEY: str | None = None
    # Qdrant maintenance: số run collections tối đa được giữ lại, cũ hơn sẽ bị xóa khi startup
    QDRANT_KEEP_LAST_N_RUNS: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
