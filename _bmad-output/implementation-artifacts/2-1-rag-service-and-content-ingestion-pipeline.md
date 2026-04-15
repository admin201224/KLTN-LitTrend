# Story 2.1: RAG Service & Content Ingestion Pipeline

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer**,
I want a working RAG service that chunks text from a URL, embeds it with local MiniLM, and stores vectors in Qdrant,
So that agent nodes have a reliable, clean knowledge base to query without any external embedding API calls.

## Acceptance Criteria

1. **Given** Qdrant is running on port 6333 and `rag.py` is implemented
2. **When** `ingest(url, run_id)` is called with a valid novel URL
3. **Then** the raw text is fetched, cleaned, and chunked into segments of ~512 tokens
4. **And** verbatim novel text is NOT stored as-is — only chunks with source metadata are embedded (NFR7 fair-use compliance)
5. **And** vectors are upserted into a Qdrant collection namespaced by `run_id` (isolated per run)
6. **And** `all-MiniLM-L6-v2` is used exclusively for embedding (zero OpenAI embedding calls)
7. **And** if the URL violates `robots.txt`, ingestion raises a `RobotsDisallowedError` and no content is stored

## Tasks / Subtasks

- [x] Create `backend/app/services/rag.py`
  - [x] `async def ingest(url: str, run_id: str) -> dict` — main entry point returning `{"chunks_count": int, "collection": str}`
  - [x] `_fetch_text(url: str) -> str` — use `httpx.AsyncClient` to fetch HTML, then `BeautifulSoup` or similar to extract readable text (strip nav, footer, scripts)
  - [x] `_check_robots(url: str) -> None` — use `urllib.robotparser.RobotFileParser` to check if scraping is allowed; raise `RobotsDisallowedError` if not
  - [x] `_chunk_text(text: str) -> list[str]` — split text into segments of ~512 tokens (use simple word-count heuristic: ~350–400 words ≈ 512 tokens for MiniLM)
  - [x] `_embed_and_store(chunks: list[str], run_id: str) -> None` — encode with `SentenceTransformer('all-MiniLM-L6-v2')`, upsert to Qdrant collection named `run_{run_id}`
  - [x] Custom exception: `class RobotsDisallowedError(Exception)` in `backend/app/core/exceptions.py`
- [x] Add `SentenceTransformer` model initialization
  - [x] Load `all-MiniLM-L6-v2` as a module-level singleton at import time (avoids repeated loading per request)
  - [x] Model downloads to local cache on first run (`~/.cache/torch/sentence_transformers/`)
- [x] Qdrant collection management
  - [x] Create Qdrant collection per run: `run_{run_id}` with vector size `384` (MiniLM output dimension) and `Distance.COSINE`
  - [x] Store metadata payload per point: `{"chunk_index": int, "source_url": str, "run_id": str, "chunk_text_preview": str}` (preview = first 100 chars only — NFR7)
  - [x] Use `qdrant_client.AsyncQdrantClient` for async compatibility with FastAPI
- [x] Add `retrieve(query: str, run_id: str, top_k: int = 5) -> list[str]` function
  - [x] Embed query with same MiniLM model
  - [x] Search `run_{run_id}` collection and return top-k chunk texts as a list
- [x] Add required dependencies (if not in pyproject.toml from Story 1.1)
  - [x] `uv add httpx beautifulsoup4 lxml`
  - [x] `sentence-transformers` should already be installed from Story 1.1
- [x] Write integration test: `tests/test_rag.py`
  - [x] Test with a real public URL (e.g., a short Project Gutenberg page)
  - [x] Assert chunk count > 0
  - [x] Assert Qdrant collection `run_{test_run_id}` exists after ingestion
  - [x] Assert `RobotsDisallowedError` raised for a URL that blocks bots

## Dev Notes

- **Model choice is non-negotiable (NFR2):** `all-MiniLM-L6-v2` is the only embedding model permitted. It produces 384-dimensional vectors, is fully offline after first download, requires no API key, and runs on CPU. Do NOT use OpenAI embeddings or any other API-backed embedding.
- **Fair Use Compliance (NFR7):** The system must NEVER store verbatim novel text. Each Qdrant point payload must only contain: `chunk_text_preview` (first 100 chars for debugging), source URL, run_id, and chunk_index — not the full chunk text. The full chunk text is used transiently for embedding only.
- **Run isolation:** Each call to `ingest()` creates a new Qdrant collection namespaced by `run_id`. This prevents cross-contamination between concurrent analysis runs and supports the Time-Travel feature (each replay can reference its original run's collection).
- **Async client:** Use `qdrant_client.AsyncQdrantClient(url="http://localhost:6333")`. The URL should come from `config.py` (`settings.QDRANT_URL`), not be hardcoded.
- **Robots.txt check:** Use Python's built-in `urllib.robotparser`. Fetch `{scheme}://{netloc}/robots.txt`, parse it, then call `rp.can_fetch("*", url)`. If `False`, raise `RobotsDisallowedError` immediately before any content is fetched.
- **Chunking strategy:** A simple token-approximation chunker is sufficient (don't add tiktoken as a dependency). Split on sentence boundaries when possible, targeting 350–400 words per chunk. Overlap of ~50 words between chunks improves retrieval accuracy and is recommended.
- **SentenceTransformer initialization time:** First call to `SentenceTransformer('all-MiniLM-L6-v2')` downloads ~90MB model. After that, it is cached. Initialize as a module-level singleton to avoid reloading per request:
  ```python
  # at module level in rag.py
  from sentence_transformers import SentenceTransformer
  _embedder = SentenceTransformer('all-MiniLM-L6-v2')
  ```
- **Embedding call pattern (from architecture):**
  ```python
  vectors = _embedder.encode(chunks).tolist()
  ```
- **Dependency on Story 1.1:** `pyproject.toml` must already include `sentence-transformers`, `langchain-qdrant`, `qdrant-client >= 1.17.1`. Verify before adding duplicates.
- **Dependency on Story 1.2:** `AnalysisState` defines `chunks: list[str]` — the output of the chunker must match this type exactly.

### Project Structure Notes

- Module lives at `backend/app/services/rag.py`
- Exception class: `backend/app/core/exceptions.py` (create if not exists)
- Tests: `tests/test_rag.py`
- Qdrant client should be initialized using `settings.QDRANT_URL` from `backend/app/core/config.py`

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture — Embedding Integration Pattern]
- [Source: _bmad-output/planning-artifacts/architecture.md#Non-Functional Requirements: NFR2, NFR7, NFR8]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 2.1: RAG Service & Content Ingestion Pipeline]
- [Source: _bmad-output/planning-artifacts/epics.md#ARCH-4: RAG Service with all-MiniLM-L6-v2]
- [Source: _bmad-output/planning-artifacts/epics.md#ARCH-12: Qdrant via Docker]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/services/rag.py`
- `backend/app/core/exceptions.py`
- `tests/test_rag.py`
- `pyproject.toml`
