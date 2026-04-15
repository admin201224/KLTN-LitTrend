# Story 2.2: Model Router & Run Metadata Store

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer**,
I want a model router that dispatches tasks to SLM or Frontier LLM based on task type, and a run metadata store that records all LLM parameters before the pipeline starts,
So that Model Tiering is enforced and every run is reproducible with a full audit trail.

## Acceptance Criteria

1. **Given** `model_router.py` and `run_store.py` are implemented
2. **When** a new analysis run is created with `run_id`, `input_url`, and `llm_params` (temperature, top_p, prompt_version)
3. **Then** `run_store.py` writes a record to `data/runs.db` BEFORE the pipeline executes (NFR5 reproducibility)
4. **And** `model_router.get_model("extraction")` returns the SLM client; `model_router.get_model("synthesis")` returns the Frontier LLM client
5. **And** scraping and chunking tasks NEVER invoke the Frontier LLM API (NFR2)
6. **And** each node's token count is appended to the run record in `runs.db` upon node completion

## Tasks / Subtasks

- [x] Create `backend/app/services/model_router.py`
  - [x] Define task type constants: `TASK_EXTRACTION = "extraction"`, `TASK_SYNTHESIS = "synthesis"`
  - [x] `get_model(task_type: str) -> BaseChatModel` — returns the appropriate LLM client:
    - `"extraction"` → SLM client (local `ChatOllama` with `llama3` or equivalent, or `ChatOpenAI` with a small model — see Dev Notes)
    - `"synthesis"` → Frontier LLM client (`ChatOpenAI` with `gpt-4o` or `ChatAnthropic` with `claude-3-5-sonnet-20241022`)
  - [x] Initialize both clients as module-level singletons; read model names and API keys from `settings` (config.py)
  - [x] If SLM is unavailable (e.g., Ollama not running), fall back and log a WARNING — do NOT crash startup
- [x] Create `backend/app/services/run_store.py`
  - [x] `async def create_run(run_id: str, input_url: str, input_hash: str, llm_params: dict) -> None`
    - Write record to `data/runs.db` table `runs` with columns: `run_id TEXT PRIMARY KEY`, `input_url TEXT`, `input_hash TEXT`, `temperature REAL`, `top_p REAL`, `prompt_version TEXT`, `status TEXT DEFAULT 'running'`, `created_at TEXT`, `parent_run_id TEXT` (nullable, for replay runs)
    - This MUST be called before pipeline execution begins (AC3 / NFR5)
  - [x] `async def append_token_count(run_id: str, node_name: str, token_count: int) -> None`
    - Append a record to `node_token_counts` table: `run_id TEXT`, `node_name TEXT`, `token_count INTEGER`, `recorded_at TEXT`
  - [x] `async def get_run(run_id: str) -> dict | None` — fetch single run record
  - [x] `async def list_runs() -> list[dict]` — fetch all runs ordered by `created_at DESC`
  - [x] `async def update_run_status(run_id: str, status: str) -> None` — update status to `'done'` or `'error'`
  - [x] Use `aiosqlite` for async SQLite access
  - [x] Create `data/` directory and `data/runs.db` with tables on first startup (idempotent `CREATE TABLE IF NOT EXISTS`)
- [x] Add `data/` to `.gitignore`
  - [x] Never commit `runs.db`, `checkpoints.db`, or any SQLite files
- [x] Update `config.py` with model settings
  - [x] `FRONTIER_LLM_MODEL: str = "gpt-4o"` (or `claude-3-5-sonnet-20241022`)
  - [x] `SLM_MODEL: str = "llama3"` (Ollama local, configurable)
  - [x] `OPENAI_API_KEY: str` (required — fail-fast if missing for synthesis tasks)
  - [x] `ANTHROPIC_API_KEY: str | None = None` (optional alternative)
- [x] Add required dependency
  - [x] `uv add aiosqlite`
  - [x] `uv add langchain-openai` (if not already present)
- [x] Write unit tests: `tests/test_model_router.py`, `tests/test_run_store.py`
  - [x] Assert `get_model("extraction")` returns different instance than `get_model("synthesis")`
  - [x] Assert `create_run()` writes a row and `get_run()` retrieves it
  - [x] Assert `append_token_count()` creates a `node_token_counts` row

## Dev Notes

- **Model Tiering is a hard architectural constraint (NFR2, ARCH-10):** 85%+ of tasks must use the SLM. The routing logic must be deterministic based on `task_type`:
  - `"extraction"` → SLM: used by Scraper (chunking/parsing) and Analyzer (pattern extraction from RAG chunks)
  - `"synthesis"` → Frontier LLM: used ONLY by Forecaster (commercial potential narrative generation)
  - There is NO case where Scraper or Analyzer should call `get_model("synthesis")` — enforce with assertions or type checks if needed
- **SLM implementation choice:** For the thesis demo, if Ollama is not running locally, the SLM client can fall back to `ChatOpenAI(model="gpt-3.5-turbo")` as a cost-effective stand-in. The key requirement is that the Frontier LLM (`gpt-4o` / Claude 3.5 Sonnet) is never called for extraction tasks. Document this fallback in `.env.example`.
- **`input_hash` for reproducibility (NFR5):** Compute as `hashlib.sha256(input_url.encode()).hexdigest()[:16]` — this allows detecting if the same URL is re-submitted and deduplicating RAG ingestion in future replays.
- **`llm_params` schema for `create_run()`:** Accept as a Python dict with keys `temperature: float`, `top_p: float`, `prompt_version: str`. Store individual columns (not JSON blob) for easier querying in the Runs History API.
- **SQLite schema — two tables required:**
  ```sql
  CREATE TABLE IF NOT EXISTS runs (
      run_id TEXT PRIMARY KEY,
      input_url TEXT NOT NULL,
      input_hash TEXT NOT NULL,
      temperature REAL NOT NULL,
      top_p REAL NOT NULL,
      prompt_version TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'running',
      created_at TEXT NOT NULL,
      parent_run_id TEXT
  );

  CREATE TABLE IF NOT EXISTS node_token_counts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      run_id TEXT NOT NULL,
      node_name TEXT NOT NULL,
      token_count INTEGER NOT NULL,
      recorded_at TEXT NOT NULL,
      FOREIGN KEY (run_id) REFERENCES runs(run_id)
  );
  ```
- **DB path:** Use `data/runs.db` relative to project root. The `data/` directory must be created programmatically if it does not exist (`Path("data").mkdir(exist_ok=True)`). Read path from `settings.DB_PATH: str = "data/runs.db"`.
- **Note for later stories:** `run_store.py` is used by the WebSocket analysis endpoint (Story 2.6) and the Runs History API (Story 4.1). Keep the interface clean and async-first — do not add synchronous variants.

### Project Structure Notes

- `backend/app/services/model_router.py`
- `backend/app/services/run_store.py`
- `data/` directory at project root (gitignored)
- `tests/test_model_router.py`, `tests/test_run_store.py`

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture — Run Metadata Storage]
- [Source: _bmad-output/planning-artifacts/architecture.md#Non-Functional Requirements: NFR2, NFR5]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 2.2: Model Router & Run Metadata Store]
- [Source: _bmad-output/planning-artifacts/epics.md#ARCH-6: SQLite run metadata store]
- [Source: _bmad-output/planning-artifacts/epics.md#ARCH-10: Model router]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/services/model_router.py`
- `backend/app/services/run_store.py`
- `backend/app/core/config.py`
- `backend/main.py`
- `.gitignore`
- `pyproject.toml`
- `tests/test_model_router.py`
- `tests/test_run_store.py`
