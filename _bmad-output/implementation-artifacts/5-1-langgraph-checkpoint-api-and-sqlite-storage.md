# Story 5.1: LangGraph Checkpoint API & SQLite Storage

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer**,
I want `GET /api/v1/checkpoints/{thread_id}` to list all persisted LangGraph checkpoints for a given run thread,
so that the frontend can display a checkpoint timeline and the replay endpoint knows which state to restore.

## Acceptance Criteria

1. **Given** a completed analysis run with `thread_id` exists and `SqliteSaver` is configured.
2. **When** `GET /api/v1/checkpoints/{thread_id}` is called.
3. **Then** it returns an ordered array of checkpoints: `[{checkpoint_id, thread_id, node_name, created_at, llm_params_snapshot}]`.
4. **And** each checkpoint represents a node boundary (after scraper, after analyzer, after forecaster, after each cyclic debate turn).
5. **And** the SQLite checkpointer stores state without data corruption across backend restarts (NFR6).
6. **And** if no checkpoints exist for `thread_id`, it returns an empty array (HTTP 200) not an error.
7. **And** the endpoint responds in under 300ms.

## Tasks / Subtasks

- [x] Implement Checkpoint API in `backend/app/api/routes/checkpoints.py`
  - [x] Define `GET /api/v1/checkpoints/{thread_id}` endpoint.
  - [x] Use `compiled_graph.get_state_history(config)` to retrieve the history of checkpoints from the `SqliteSaver`.
- [x] Ensure `SqliteSaver` is correctly initialized in `backend/app/graph/checkpointer.py`.
- [x] Wire the route into `backend/app/api/router.py`.

## Dev Notes

- **Implementation details**: Use `compiled_graph.get_state_history(config)` where `config = {"configurable": {"thread_id": thread_id}}`. Iterate through the results to build the response array.
- **Data Persistence**: Verify that checkpoints are actually being created after each node by checking `data/checkpoints.db`.

### Project Structure Notes

- `backend/app/api/routes/checkpoints.py`: New route file.
- `backend/app/graph/checkpointer.py`: Configuration of the checkpointer.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 5.1: LangGraph Checkpoint API & SQLite Storage]
- [Source: _bmad-output/planning-artifacts/architecture.md#ARCH-5: SQLite checkpointer via LangGraph SqliteSaver]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `backend/app/graph/checkpointer.py`
- `backend/app/graph/graph.py`
- `backend/app/api/routes/checkpoints.py`
- `backend/app/api/router.py`
