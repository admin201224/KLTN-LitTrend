# Story 4.2: Debate History Chat Bubble UI

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user (or academic evaluator)**,
I want to open a "Debate History" tab and see all agent messages as a chat bubble conversation — each bubble clearly attributed to its agent with distinct colors and avatar icons,
so that I can follow exactly how the AI team reasoned and arrived at its conclusion — proving the system is not a black box.

## Acceptance Criteria

1. **Given** an analysis run has completed and `debate_messages` contains at least one entry.
2. **When** the user opens the "Debate History" tab.
3. **Then** each message renders as a chat bubble with: agent avatar icon, agent name label in role color (Scraper=Blue, Analyzer=Cyan, Forecaster=Purple), message content, and timestamp in muted `--text-xs` style.
4. **And** bubbles are ordered chronologically (oldest top, newest bottom) and the log is scrollable.
5. **And** Cyclic debate turns are distinguished by a divider: "Cross-check Round [N]" between each debate cycle.
6. **And** the tab is accessible after pipeline completion without a page reload.
7. **And** if no Cyclic debate occurred, a message shows: "Agents reached consensus on first pass — no debate required".

## Tasks / Subtasks

- [x] Implement Debate History UI in `frontend/index.html`
  - [x] Add the "Debate History" tab/panel container.
  - [x] Define the chat bubble and divider HTML templates.
- [x] Implement rendering logic in `frontend/js/app.js`
  - [x] Create `renderDebateHistory(messages)` function.
  - [x] Map `messages` to chat bubble components.
  - [x] Insert "Cross-check Round [N]" dividers based on the `round` field in `DebateMessage`.
  - [x] Handle the case where no messages are present.
- [x] Update `frontend/css/styles.css`
  - [x] Style for `.chat-bubble` (left/right alignment or consistent styling with agent icons).
  - [x] Style for `.agent-avatar` and `.agent-name-label` using role colors.
  - [x] Style for `.debate-divider`.

## Dev Notes

- **Aesthetics**: Use the glassmorphism and dark mode theme. Chat bubbles should look modern and clean.
- **Agent Colors**:
  - Scraper: Blue (`#3b82f6`)
  - Analyzer: Cyan (`#00d4ff`)
  - Forecaster: Purple (`#8b5cf6`)
- **Ordering**: Messages must be chronological.

### Project Structure Notes

- `frontend/index.html`: UI container.
- `frontend/js/app.js`: Implementation of rendering.
- `frontend/css/styles.css`: Styling.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 4.2: Debate History Chat Bubble UI]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR9]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/js/app.js`
- `frontend/css/styles.css`
