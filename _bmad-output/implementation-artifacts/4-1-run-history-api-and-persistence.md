# Story 4.1: Run History API & Persistence

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer**,
I want `GET /api/v1/runs` and `GET /api/v1/runs/{run_id}` endpoints that return all past run metadata and full debate messages,
so that the frontend can list every analysis run and retrieve complete agent conversation logs for any selected run.

## Acceptance Criteria

1. **Given** at least one completed analysis run exists in `data/runs.db`.
2. **When** `GET /api/v1/runs` is called.
3. **Then** it returns an array of run summaries: `[{run_id, input_url, created_at, status, agent_count, sources_processed}]` (HTTP 200).
4. **And** when `GET /api/v1/runs/{run_id}` is called.
5. **Then** it returns full run detail including `debate_messages` array: `[{agent, content, timestamp, model_used}]`.
6. **And** if `run_id` does not exist, the endpoint returns HTTP 404 with `{"detail": "Run not found", "code": "RUN_NOT_FOUND"}`.
7. **And** the `debate_messages` array is ordered chronologically by timestamp.
8. **And** both endpoints respond in under 500ms for up to 100 stored runs.

## Tasks / Subtasks

- [x] Implement History API in `backend/app/api/routes/history.py`
  - [x] Define `GET /api/v1/runs` endpoint.
  - [x] Define `GET /api/v1/runs/{run_id}` endpoint.
  - [x] Use `run_store.py` (implemented in Story 2.2) to query the `data/runs.db`.
- [x] Update `backend/app/services/run_store.py`
  - [x] Ensure `list_runs()` and `get_run(run_id)` are robustly implemented.
  - [x] Implement retrieval of `debate_messages` from the LangGraph checkpoint store (or from a secondary table in `runs.db` if messages were persisted there during Story 2.5). Actually, ARCH-11 and ARCH-8 suggest debate messages should be retrieved. Since `forecaster_node` in Story 2.5 appends to `debate_messages` in the state, these can be retrieved from the LangGraph checkpointer using the `thread_id`.
- [x] Wire the route into `backend/app/api/router.py`.

## Dev Notes

- **Data Source**: Run metadata comes from `runs.db`. Debate messages come from the LangGraph checkpointer (state snapshot) using `compiled_graph.get_state(config)`. The `thread_id` (stored in the `runs` table) is the link to use with the checkpointer.
- **Error Handling**: Return clear error codes as specified in the architecture document.
- **Performance**: Ensure efficient SQL queries for listing runs.

### Project Structure Notes

- `backend/app/api/routes/history.py`: New route file.
- `backend/app/services/run_store.py`: Persistence interface.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 4.1: Run History API & Persistence]
- [Source: _bmad-output/planning-artifacts/architecture.md#ARCH-8: Full REST API surface]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `backend/app/api/routes/history.py`
- `backend/app/services/run_store.py`
- `backend/app/api/router.py`
- `backend/app/api/routes/analysis.py`
- `tests/test_run_store.py`
- `tests/test_history_api.py`
