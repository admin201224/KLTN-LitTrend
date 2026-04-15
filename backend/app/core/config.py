from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    LANGSMITH_API_KEY: str | None = None
    LANGCHAIN_PROJECT: str = "littrend-ai"
    QDRANT_URL: str
    FRONTIER_LLM_MODEL: str = "gpt-4o"
    SLM_MODEL: str = "gpt-4o-mini"
    DB_PATH: str = "data/runs.db"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
