# Story 4.3: Developer / Debug Mode Toggle

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer or academic evaluator**,
I want a "Debug Mode" toggle in the header that switches the layout to a split-screen view — analytics dashboard left, agent panel always visible right,
so that I can demonstrate the multi-agent architecture with both output data and agent reasoning simultaneously visible during a thesis defense.

## Acceptance Criteria

1. **Given** the dashboard is in default Editorial Flow (single-column) layout.
2. **When** the user clicks the "Debug Mode" toggle in the header.
3. **Then** the layout switches to a 65/35 fixed split: analytics panels (left 65%) and Agent Activity / Debate History (right 35%, independently scrollable) — UX-DR11.
4. **And** the toggle label changes to "Exit Debug Mode" with a distinct active style.
5. **And** clicking "Exit Debug Mode" restores the single-column Editorial Flow layout.
6. **And** the layout switch animation completes in under 300ms with a smooth CSS transition.
7. **And** the debug toggle state persists across page refresh via `localStorage`.

## Tasks / Subtasks

- [x] Implement Toggle Button in `frontend/index.html`
  - [x] Add the toggle button to the header with `id="debug-mode-toggle"`.
- [x] Implement layout switching in `frontend/css/styles.css`
  - [x] Add a body class `.debug-mode` that modifies the layout using CSS Grid or Flexbox.
  - [x] Define the 65/35 split rules and scrolling behaviors.
  - [x] Add transition effects for the layout switch.
- [x] Implement logic in `frontend/js/app.js`
  - [x] Create `toggleDebugMode()` function.
  - [x] Wire the button click to the function.
  - [x] Persist the state in `localStorage`.
  - [x] Check `localStorage` on page load and apply the class if necessary.

## Dev Notes

- **Layout Utility**: Consider using a container with a class that changes its display property when `.debug-mode` is present on the body.
- **Persistence**: `localStorage.setItem('debugMode', 'true')` is sufficient.
- **UX**: Ensure the animation is smooth (< 300ms) to avoid jarring shifts.

### Project Structure Notes

- `frontend/index.html`: Header button.
- `frontend/js/app.js`: Logic for toggling and persistence.
- `frontend/css/styles.css`: Layout rules.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 4.3: Developer / Debug Mode Toggle]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR11]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/css/styles.css`
- `frontend/js/app.js`
