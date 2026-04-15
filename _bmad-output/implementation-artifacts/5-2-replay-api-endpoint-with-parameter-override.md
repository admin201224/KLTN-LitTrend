# Story 5.2: Replay API Endpoint with Parameter Override

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **researcher**,
I want to call `POST /api/v1/replay` with a `checkpoint_id` and new LLM parameters, and have the pipeline re-execute from that node forward,
so that I can test how different temperature or prompt versions change the outcome — without re-scraping or re-embedding the source content.

## Acceptance Criteria

1. **Given** a valid `checkpoint_id` exists and `POST /api/v1/replay` is called with `{checkpoint_id, llm_params: {temperature, top_p, prompt_version}}`.
2. **When** the replay executes.
3. **Then** LangGraph restores state from `checkpoint_id` and executes only the nodes AFTER that checkpoint (NFR6 — no redundant Qdrant ingestion).
4. **And** the overridden `llm_params` are written to `runs.db` as a new replay run record with `parent_run_id` reference (NFR5).
5. **And** replay events stream via WebSocket using the same event schema as a fresh run.
6. **And** the API returns `{replay_run_id, thread_id}` (HTTP 202) immediately without blocking.
7. **And** if `checkpoint_id` is invalid, it returns HTTP 404 with `{"detail": "Checkpoint not found", "code": "CHECKPOINT_NOT_FOUND"}`.

## Tasks / Subtasks

- [x] Implement Replay API in `backend/app/api/routes/checkpoints.py`
  - [x] Define `POST /api/v1/replay` endpoint.
  - [x] Logic to restore state: `compiled_graph.update_state(config, None, as_node=node_name)` or `compiled_graph.ainvoke(None, config={"configurable": {"thread_id": thread_id, "checkpoint_id": checkpoint_id}})` depending on LangGraph version and the specific replay pattern selected.
  - [x] Create a new entry in `runs.db` via `run_store.create_run()` with `parent_run_id` set to the original `run_id`.
  - [x] Launch the replay as a background task.
  - [x] Emit events via WebSocket broadcaster.

## Dev Notes

- **Implementation details**: `compiled_graph.ainvoke(None, config)` where `config` contains the `checkpoint_id` (usually passed as `checkpoint_id` or `thread_ts`) is how LangGraph resumes from a specific point.
- **Reproducibility**: Ensure the new `run_id` is linked back to the original for auditing.
- **WebSocket**: Use the same broadcaster and event schema so the frontend doesn't need new logic to handle replay streams.

### Project Structure Notes

- `backend/app/api/routes/checkpoints.py`: Endpoint implementation.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 5.2: Replay API Endpoint with Parameter Override]
- [Source: _bmad-output/planning-artifacts/architecture.md#API & Communication Patterns — POST /api/v1/replay]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `backend/app/api/routes/checkpoints.py`
- `tests/test_replay_api.py`
