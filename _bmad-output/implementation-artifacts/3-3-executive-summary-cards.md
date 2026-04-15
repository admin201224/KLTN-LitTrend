# Story 3.3: Executive Summary Cards

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want to see Executive Summary Cards showing AI-generated Findings and Strategic Recommendations after analysis completes,
so that I can immediately grasp the key insights without reading through every chart in detail.

## Acceptance Criteria

1. **Given** the pipeline has completed and `forecast_result` contains structured findings.
2. **When** the dashboard results section renders.
3. **Then** two `glass-card` panels appear: "Key Findings" and "Strategic Recommendations".
4. **And** each card is populated with AI-generated text from `forecast_result.findings` and `forecast_result.recommendations`.
5. **And** a success banner displays: "Analysis Complete — 3 agents, [X] sources processed" (UX-DR8).
6. **And** the "Run Analysis" button transitions to a secondary-styled "New Analysis" button (UX-DR8).
7. **And** the "Export PDF Report" `btn-export` appears prominently and pulses once with a glow animation (UX-DR8).

## Tasks / Subtasks

- [x] Update `frontend/js/app.js` to handle summary display
  - [x] Implement `renderSummary(forecastResult)` function.
  - [x] Populate `#key-findings-list` and `#recommendations-list` with data from `forecast_result`.
  - [x] Show the success banner with counts (agents, sources).
  - [x] Toggle button styles: Hide "Run Analysis", show "New Analysis" and "Export PDF Report".
- [x] Implement UI State Transitions
  - [x] Add the pulse animation class to the export button upon render.
  - [x] Ensure the results section (which was hidden) becomes visible with a fade-in effect.

## Dev Notes

- **UX Consistency**: Ensure the `glass-card` style matches the rest of the dashboard.
- **Dynamic Content**: If findings or recommendations are empty, provide a fallback message like "No specific findings generated for this analysis."
- **Button States**: The transition from "Run Analysis" to "New Analysis" is important for the "Run-Again" workflow. "New Analysis" should clear the previous state.
- **Source Count**: The source count should be derived from the number of chunks or a specific `sources_processed` field in the `pipeline_done` event.

### Project Structure Notes

- `frontend/index.html`: Ensure containers like `#key-findings-list` and `#recommendations-list` exist.
- `frontend/js/app.js`: Logic for DOM population and state transitions.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 3.3: Executive Summary Cards]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR8]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/js/app.js`
- `frontend/css/styles.css`
