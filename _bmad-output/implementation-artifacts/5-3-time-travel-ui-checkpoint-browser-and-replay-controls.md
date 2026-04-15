# Story 5.3: Time Travel UI — Checkpoint Browser & Replay Controls

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **researcher**,
I want a Time Travel panel that shows all checkpoints as a visual timeline and lets me select one, adjust LLM parameters, and trigger a replay — then see the updated results in the same dashboard,
so that I can quickly compare how parameter changes affect the forecast output without incurring new scraping costs.

## Acceptance Criteria

1. **Given** a completed analysis run exists with at least 3 checkpoints.
2. **When** the user opens the "Time Travel" section.
3. **Then** all checkpoints are displayed as a vertical timeline: node name, timestamp, and a summary of the state at that point.
4. **And** clicking a checkpoint selects it (highlighted with cyan accent border).
5. **And** a parameter panel appears below the timeline showing editable fields: temperature (0.0–1.0 slider), top_p (0.0–1.0 slider), prompt_version (dropdown of available versions).
6. **And** clicking "Replay from Here" calls `POST /api/v1/replay` and connects to the new WebSocket stream.
7. **And** replay results populate the same dashboard charts and summary cards (overwriting current results).
8. **And** a "Replaying from: [node_name] checkpoint" banner is shown during replay so the user knows it is not a fresh run.
9. **And** after replay completes, a cost indicator shows: "Replay cost: ~0 scraping tokens saved" confirming RAG was not re-invoked.

## Tasks / Subtasks

- [x] Implement Time Travel UI in `frontend/index.html`
  - [x] Add the "Time Travel" section/panel container.
  - [x] Define the timeline and parameter form HTML.
- [x] Implement rendering/interaction logic in `frontend/js/app.js`
  - [x] Create `renderTimeTravel(checkpoints)` function.
  - [x] Setup event listeners for checkpoint selection and the "Replay from Here" button.
  - [x] Implement the replay trigger logic: call `api.postReplay()` and handle the incoming WebSocket stream just like a normal run.
- [x] Update `frontend/css/styles.css`
  - [x] Style for the vertical timeline and parameter controls.
  - [x] Style for the "Replay" banner.

## Dev Notes

- **UX/UI**: The vertical timeline should look like a "git graph" or a standard history log.
- **Data Flow**: When a replay starts, the `app.js` should reset the relevant UI parts (charts, logs) but keep the "Time Travel" context clear to the user.
- **Cost Indicator**: Mentioning "scraping tokens saved" is a nice academic touch to show the value of the checkpointer.

### Project Structure Notes

- `frontend/index.html`: UI container.
- `frontend/js/app.js`: Implementation of interactions.
- `frontend/js/api.js`: Ensure `postReplay` is available.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 5.3: Time Travel UI — Checkpoint Browser & Replay Controls]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR10]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/js/app.js`
- `frontend/css/styles.css`
- `frontend/js/api.js`
