# Story 2.3: Scraper Agent Node

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want the Scraper Agent to fetch and structure content from my input URL,
So that downstream agents have clean, chunked text data to analyze without any manual preprocessing.

## Acceptance Criteria

1. **Given** a valid novel URL is submitted and the RAG service is operational
2. **When** the Scraper node executes within the LangGraph pipeline
3. **Then** it calls `rag.ingest(url, run_id)` and emits a WebSocket event: `{"type": "node_complete", "agent": "scraper", "content": "Scraped X chunks", ...}`
4. **And** `AnalysisState.raw_text` and `AnalysisState.chunks` are populated in graph state
5. **And** the node's token count is recorded to the run metadata store via `run_store.append_token_count()`
6. **And** if scraping fails (network error, robots.txt block), a `{"type": "error", "agent": "scraper", ...}` event is emitted and the pipeline halts with a user-readable error message

## Tasks / Subtasks

- [x] Create `backend/app/agents/scraper.py`
  - [x] `async def scraper_node(state: AnalysisState, config: RunnableConfig) -> dict` — LangGraph node function signature
  - [x] Emit `node_start` event via the WebSocket broadcaster at the top of the function (see Dev Notes for event emission pattern)
  - [x] Call `await rag.ingest(state["input_url"], state["run_id"])` — get back `{"chunks_count": int, ...}`
  - [x] Populate return dict with state updates: `{"raw_text": fetched_text, "chunks": chunks_list}`
  - [x] Call `await run_store.append_token_count(state["run_id"], "scraper", token_count)` — token count for scraper is ~0 (no LLM call); log `0` or actual tokenizer estimate
  - [x] Emit `node_complete` event: `{"type": "node_complete", "agent": "scraper", "content": f"Scraped {chunks_count} chunks", "timestamp": ..., "token_count": 0, "model_used": "SLM"}`
  - [x] Wrap in try/except: catch `RobotsDisallowedError` and generic `Exception`; emit `{"type": "error", "agent": "scraper", "content": str(e), "timestamp": ...}` and re-raise to halt pipeline
- [x] Create `backend/app/core/broadcaster.py`
  - [x] `class WebSocketBroadcaster` — singleton that holds active WebSocket connections keyed by `thread_id`
  - [x] `async def send_event(thread_id: str, event: dict) -> None` — serialize event to JSON and send to registered WebSocket (if connected)
  - [x] `def register(thread_id: str, ws: WebSocket) -> None` and `def unregister(thread_id: str) -> None`
  - [x] Import and use this broadcaster from all agent nodes — keeps agent logic decoupled from FastAPI WebSocket details
- [x] Wire Scraper node into the LangGraph graph
  - [x] In `backend/app/graph/graph.py`, add `scraper_node` as the first node: `graph.add_node("scraper", scraper_node)`
  - [x] Add edge from `START` to `"scraper"`: `graph.add_edge(START, "scraper")`
  - [x] Compile graph with `checkpointer` (from Story 1.2 / `checkpointer.py`)
- [x] Unit test: `tests/test_scraper_node.py`
  - [x] Mock `rag.ingest()` to avoid real HTTP calls
  - [x] Assert state dict is populated with `raw_text` and `chunks`
  - [x] Assert `broadcaster.send_event()` was called with correct event type

## Dev Notes

- **LangGraph node signature:** Every agent node must follow this exact signature:
  ```python
  async def scraper_node(state: AnalysisState, config: RunnableConfig) -> dict:
  ```
  The return value is a **partial state update dict** — only include keys that changed. LangGraph merges it with the existing state.

- **State fields to update (from Story 1.2 AnalysisState):**
  - `raw_text: str` — the full extracted text from the URL
  - `chunks: Annotated[list[str], operator.add]` — chunks returned by `rag.ingest()`. Because this uses `operator.add` reducer, the return dict should be `{"chunks": new_chunks}` not a full replacement.

- **WebSocket event emission:** In this story, the `broadcaster` is a module-level singleton. Nodes call `await broadcaster.send_event(state["thread_id"], event_dict)`. The broadcaster holds WebSocket references registered by the `/ws/{thread_id}` endpoint (Story 2.6). For Stories 2.3–2.5, stub out `broadcaster.send_event()` to no-op if no WebSocket is registered — the node logic must not crash when running tests without a live WebSocket.

- **Event schema (from architecture — do not deviate):**
  ```json
  {
    "type": "node_start" | "node_complete" | "error",
    "agent": "scraper",
    "content": "...",
    "timestamp": "<ISO8601>",
    "token_count": 0,
    "model_used": "SLM"
  }
  ```

- **Model usage:** The Scraper node does NOT call any LLM (neither SLM nor Frontier). It only calls `rag.ingest()` which uses the MiniLM embedder. `model_used` in the event should still be `"SLM"` for consistency with the event schema.

- **Error handling contract:** If an error occurs, the Scraper node must:
  1. Emit a `{"type": "error", ...}` event via the broadcaster
  2. Re-raise the exception — LangGraph will catch it and halt the pipeline naturally
  3. The WebSocket endpoint (Story 2.6) will catch the halted graph and close the connection cleanly

- **Dependency chain:** This story depends on:
  - Story 1.2 (`AnalysisState` in `state.py`)
  - Story 2.1 (`rag.ingest()` in `rag.py` and `RobotsDisallowedError`)
  - Story 2.2 (`run_store.append_token_count()`)
  - `graph.py` must exist (stub from Story 1.2)

- **Graph compilation:** Story 2.3 adds only the Scraper node. The graph doesn't need to run end-to-end yet — subsequent stories (2.4, 2.5) will add Analyzer and Forecaster nodes. Compile the graph with just `START → scraper → END` for now, and update edges in Stories 2.4 and 2.5.

### Project Structure Notes

- `backend/app/agents/scraper.py` — Scraper node function
- `backend/app/core/broadcaster.py` — WebSocket event broadcaster singleton
- `backend/app/graph/graph.py` — updated to wire Scraper as first node
- `tests/test_scraper_node.py`

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#API & Communication Patterns — WebSocket Event Schema]
- [Source: _bmad-output/planning-artifacts/architecture.md#Code Organization: agents/ layer]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 2.3: Scraper Agent Node]
- [Source: _bmad-output/planning-artifacts/epics.md#ARCH-7: WebSocket event schema]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/agents/scraper.py`
- `backend/app/core/broadcaster.py`
- `backend/app/graph/graph.py`
- `backend/app/services/rag.py`
- `tests/test_scraper_node.py`
