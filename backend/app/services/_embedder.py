"""
Shared SentenceTransformer singleton.
Both rag.py and market_rag.py import from here to avoid loading the model twice
(~90 MB in memory, ~2s startup per load).
"""
from functools import lru_cache
from sentence_transformers import SentenceTransformer

_MODEL_NAME = "all-MiniLM-L6-v2"

@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    """Return a shared, lazily-initialised SentenceTransformer instance."""
    return SentenceTransformer(_MODEL_NAME)
