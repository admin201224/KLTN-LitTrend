# Story 2.6: WebSocket Streaming & Analysis API Endpoint

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want to click "Run Analysis" and see all agent events stream into the Agent Activity Panel in real time,
So that I can watch the AI team work live — with agent cards, progress bar, and Cyclic Logic visual cues — instead of staring at a spinner.

## Acceptance Criteria

1. **Given** the hero section input has a valid URL and user clicks "Run Analysis"
2. **When** `POST /api/v1/analyze` is called with `{"url": "..."}`
3. **Then** the API returns `{"run_id": "...", "thread_id": "..."}` (HTTP 202) immediately without blocking
4. **And** the frontend connects to `WebSocket /ws/{thread_id}` and receives `node_start`, `agent_message`, `node_complete`, and `pipeline_done` events in the defined schema
5. **And** the Agent Activity Panel renders 3 sequential agent cards (Scraper=Blue `#3b82f6`, Analyzer=Cyan `#00d4ff`, Forecaster=Purple `#8b5cf6`) with live monospace log streams
6. **And** the global progress bar advances 0% → 33% → 66% → 100% as each agent node completes
7. **And** when Cyclic Logic is active, both Analyzer and Forecaster cards highlight simultaneously with a "cross-checking" badge between them (UX-DR6)
8. **And** WebSocket disconnection or errors result in a `{"type": "error", ...}` event; the frontend displays an inline error banner (not a blocking modal)

## Tasks / Subtasks

- [x] Create `backend/app/api/routes/analysis.py`
  - [x] `POST /api/v1/analyze` endpoint:
    - Request body: `class AnalyzeRequest(BaseModel): url: HttpUrl; llm_params: LLMParams | None = None`
    - `LLMParams(BaseModel): temperature: float = 0.7; top_p: float = 0.9; prompt_version: str = "v1"`
    - Generate `run_id = str(uuid4())` and `thread_id = str(uuid4())`
    - Call `await run_store.create_run(run_id, str(url), input_hash, llm_params.dict())`
    - Launch pipeline as a background task: `background_tasks.add_task(run_pipeline, thread_id, run_id, str(url), llm_params)`
    - Return `JSONResponse({"run_id": run_id, "thread_id": thread_id}, status_code=202)`
  - [x] `async def run_pipeline(thread_id, run_id, url, llm_params)` background function:
    - Create LangGraph config: `{"configurable": {"thread_id": thread_id}}`
    - Invoke compiled graph: `await graph.ainvoke({"input_url": url, "run_id": run_id, "thread_id": thread_id, "llm_params": llm_params.dict()}, config=config)`
    - On success: emit `{"type": "pipeline_done", "content": {"forecast_result": ..., "analysis_result": ...}, "timestamp": ...}`
    - On exception: emit `{"type": "error", "content": str(e), "timestamp": ...}`
    - Always call `await run_store.update_run_status(run_id, "done" | "error")`
  - [x] `WebSocket /ws/{thread_id}` endpoint:
    - On connect: `broadcaster.register(thread_id, websocket)`
    - Keep alive with `await websocket.receive_text()` loop (ignore client messages)
    - On disconnect: `broadcaster.unregister(thread_id)`
    - Wrap in try/except `WebSocketDisconnect`
- [x] Create `backend/app/api/routes/health.py`
  - [x] `GET /api/v1/health/qdrant` endpoint:
    - Try `await qdrant_client.get_collections()` (or health check endpoint)
    - Return `{"status": "connected"}` (HTTP 200) on success
    - Return `{"status": "disconnected"}` (HTTP 200) on failure — never 500 (frontend needs a stable response)
- [x] Create `backend/app/api/router.py`
  - [x] Aggregate all route modules: `analysis`, `health` (and future: `history`, `checkpoints`)
  - [x] Register with prefix `/api/v1`
- [x] Update `backend/main.py`
  - [x] Include the API router: `app.include_router(api_router)`
  - [x] Ensure StaticFiles mount is AFTER API routes (order matters — StaticFiles catches all unmatched paths)
  - [x] Add CORS middleware if needed (should not be needed since FastAPI serves both API and frontend)
- [x] Update `frontend/js/api.js` (stub from Story 1.4)
  - [x] `export async function startAnalysis(url, llmParams)` — `POST /api/v1/analyze`, return `{run_id, thread_id}`
  - [x] `export function connectWebSocket(threadId, onEvent)` — opens `WebSocket ws://localhost:8000/ws/{threadId}`, calls `onEvent(parsedData)` for each message, auto-closes on `pipeline_done` or `error`
  - [x] `export function disconnectWebSocket()` — explicit close method
- [x] Update `frontend/js/app.js` (stub from Story 1.4)
  - [x] Wire "Run Analysis" button click → `api.startAnalysis(url)` → `api.connectWebSocket(threadId, handleEvent)`
  - [x] `handleEvent(event)` dispatcher:
    - `node_start` → highlight corresponding agent card, set status to "Working..."
    - `agent_message` → append message text to agent's `agent-log` div; if `content` contains `"Cross-checking"` → add `cross-checking` class to both Analyzer and Forecaster cards
    - `node_complete` → advance progress bar (+33%); update agent card to "Complete ✓"
    - `pipeline_done` → advance progress to 100%, store `event.content` for charts (covered in Epic 3), show success banner
    - `error` → show inline error banner (not modal); reset button to "Run Analysis"
  - [x] Progress bar logic: `0%` on start, `33%` on scraper complete, `66%` on analyzer complete, `100%` on forecaster complete

## Dev Notes

- **Non-blocking API (HTTP 202):** The `POST /api/v1/analyze` endpoint must return immediately after creating the run record and launching the background task. It must NEVER `await` the pipeline execution inline — that would block the HTTP response for up to 300 seconds (NFR1).

- **`pipeline_done` event carries full results:** The `content` field of `pipeline_done` must include the full `forecast_result` and `analysis_result` dicts from the final graph state. This is how the frontend gets data to populate charts (Epic 3). Structure:
  ```json
  {
    "type": "pipeline_done",
    "agent": null,
    "content": {
      "forecast_result": { ... ForecastResult ... },
      "analysis_result": { ... AnalysisResult ... },
      "debate_messages": [ ... ],
      "run_id": "...",
      "sources_processed": 42
    },
    "timestamp": "ISO8601",
    "token_count": null,
    "model_used": null
  }
  ```

- **WebSocket lifecycle:** The connection at `/ws/{thread_id}` must:
  1. Wait for the broadcaster to push events (the pipeline runs in a background task)
  2. Never time out before `pipeline_done` or `error` is sent
  3. After sending `pipeline_done` or `error`, close the connection gracefully from the server side

- **Broadcaster singleton wiring:** The `broadcaster` from Story 2.3 must be imported as a true app-level singleton. Use a module-level instance in `broadcaster.py` and import it in both the route handlers and agent nodes. FastAPI's dependency injection is NOT needed here — a simple module-level singleton is correct.

- **Cross-checking UX trigger (UX-DR6):** The frontend detects Cyclic Logic visually by checking for `{"type": "agent_message", "content": "Cross-checking..."}` events (emitted in Story 2.5). The `handleEvent` function in `app.js` adds a `cross-checking` CSS class to both the Analyzer and Forecaster agent cards when this event arrives. Remove the class when the next `node_complete` for `forecaster` arrives.

- **Error banner, not modal:** All errors (network, scraping, LLM failure) must display as an inline `<div class="error-banner">` below the hero input — not a `window.alert()` or modal overlay. This keeps the UI composable and non-blocking. Include a ✕ dismiss button.

- **`input_hash` in `POST /analyze`:** Compute as `hashlib.sha256(url.encode()).hexdigest()[:16]` in the route handler before calling `run_store.create_run()`.

- **LLMParams default values:** If `llm_params` is omitted from the request, use defaults: `temperature=0.7`, `top_p=0.9`, `prompt_version="v1"`. These defaults must match what agents expect.

- **Graph access from routes:** The compiled LangGraph `graph` object must be accessible from `run_pipeline()`. Initialize and compile it once in `backend/app/graph/graph.py` at module level (call `compile()` once, store as `compiled_graph = graph.compile(checkpointer=checkpointer)`). Import `compiled_graph` in `analysis.py`.

### Project Structure Notes

- `backend/app/api/routes/analysis.py` — POST /analyze, WebSocket /ws/{thread_id}
- `backend/app/api/routes/health.py` — GET /health/qdrant
- `backend/app/api/router.py` — APIRouter aggregator
- `backend/main.py` — updated with router and correct StaticFiles mount order
- `frontend/js/api.js` — WebSocket client + REST wrappers (update stub from Story 1.4)
- `frontend/js/app.js` — event dispatcher and UI state machine (update stub from Story 1.4)

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#API & Communication Patterns — REST Endpoints & WebSocket Event Schema]
- [Source: _bmad-output/planning-artifacts/architecture.md#Frontend Architecture — Module Responsibilities]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 2.6: WebSocket Streaming & Analysis API Endpoint]
- [Source: _bmad-output/planning-artifacts/epics.md#FR6: WebSocket real-time streaming]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR4, UX-DR5, UX-DR6: Hero, Agent Activity Panel, Cross-checking visual]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/api/routes/analysis.py`
- `backend/app/api/routes/health.py`
- `backend/app/api/router.py`
- `backend/main.py`
- `frontend/js/api.js`
- `frontend/js/app.js`
- `frontend/index.html`
- `frontend/css/styles.css`
- `tests/test_api_endpoints.py`
