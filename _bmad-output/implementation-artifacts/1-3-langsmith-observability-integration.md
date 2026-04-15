# Story 1.3: LangSmith Observability Integration

Status: done

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer/researcher**,
I want LangSmith tracing configured and active for all LangGraph operations,
So that 100% of agent-to-agent communication paths are observable and traceable in the LangSmith dashboard.

## Acceptance Criteria

1. **Given** `LANGSMITH_API_KEY` and `LANGCHAIN_PROJECT` are set in `.env`
2. **When** the FastAPI server starts
3. **Then** `backend/app/core/observability.py` initializes LangSmith tracing with no errors
4. **And** a test LangGraph invocation produces a visible trace in the LangSmith UI under the configured project name
5. **And** if `LANGSMITH_API_KEY` is absent, the server still starts but logs a WARNING: `"LangSmith tracing disabled — set LANGSMITH_API_KEY to enable"`
6. **And** tracing does not add more than 2 seconds to cold-start time

## Tasks / Subtasks

- [x] Create `backend/app/core/observability.py`
  - [x] Read `LANGSMITH_API_KEY` and `LANGCHAIN_PROJECT` from `config.py` (pydantic-settings)
  - [x] Set the required LangSmith environment variables: `LANGCHAIN_TRACING_V2=true`, `LANGCHAIN_ENDPOINT`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT`
  - [x] If `LANGSMITH_API_KEY` is missing/empty, log a `WARNING` message and skip tracing init (graceful degradation — server must NOT crash)
- [x] Integrate into app lifespan
  - [x] Call `observability.init()` (or equivalent) during FastAPI app startup lifespan in `backend/main.py`
- [x] Update `config.py`
  - [x] Add optional `LANGSMITH_API_KEY: str | None = None` and `LANGCHAIN_PROJECT: str = "littrend-ai"` to the settings class
- [x] Update `.env.example`
  - [x] Add `LANGSMITH_API_KEY=` and `LANGCHAIN_PROJECT=littrend-ai` placeholder entries
- [x] Manual verification
  - [x] Start server with valid `LANGSMITH_API_KEY`, trigger a minimal LangGraph run, confirm a trace appears in the LangSmith cloud UI under the correct project name
  - [x] Start server WITHOUT `LANGSMITH_API_KEY`, confirm it starts cleanly with the WARNING log

## Dev Notes

- **LangSmith Integration Pattern:** LangSmith tracing for LangGraph is enabled by setting environment variables (`LANGCHAIN_TRACING_V2`, etc.) before the graph is compiled — the SDK auto-injects callbacks across all nodes. No explicit per-node callback wiring is needed with modern `langsmith >= 0.1.x` + `langgraph`.
- **Key env vars required at runtime:**
  ```
  LANGCHAIN_TRACING_V2=true
  LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
  LANGCHAIN_API_KEY=<your LANGSMITH_API_KEY value>
  LANGCHAIN_PROJECT=littrend-ai
  ```
- **Dependency:** `langsmith` is already listed in architecture dependencies (`uv add langsmith`). Ensure it is present in `pyproject.toml` from Story 1.1.
- **NFR reference:** NFR3 requires 100% observability of all agent-to-agent communication paths. LangSmith is the designated tool for this and must be treated as infrastructure-level, not a feature.
- **Tracing cold-start impact:** LangSmith client initialization is lightweight (just env var reads + an HTTP health ping). The 2-second limit in AC6 is very conservative and will easily be met.
- **Graceful degradation is mandatory:** Academic demos may run without a LangSmith key. The system must never refuse to start due to a missing optional observability key.

### Project Structure Notes

- Module lives at `backend/app/core/observability.py` — alongside `config.py` in the `core/` layer.
- `observability.py` should export a single `init_tracing()` function called once at startup.
- Never import `observability` from agent nodes directly — tracing is ambient (via env vars), not explicit callbacks.

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Infrastructure & Deployment]
- [Source: _bmad-output/planning-artifacts/architecture.md#Cross-Cutting Concerns Identified — Observability]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.3: LangSmith Observability Integration]
- [Source: _bmad-output/planning-artifacts/epics.md#NFR3, NFR5 — Observability & Reproducibility]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/core/observability.py`
- `backend/app/core/config.py`
- `backend/main.py`
- `.env.example`
