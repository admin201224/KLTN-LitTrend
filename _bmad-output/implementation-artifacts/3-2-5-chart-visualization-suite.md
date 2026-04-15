# Story 3.2: 5-Chart Visualization Suite

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want to see the full 5-chart analysis suite populate with real data after the pipeline completes,
so that I can visually understand the IP's sentiment profile, genre trends, commercial forecast, YoY growth, and competitive positioning at a glance.

## Acceptance Criteria

1. **Given** the pipeline has emitted `pipeline_done` with `forecast_result` and `analysis_result` as JSON payload.
2. **When** `charts.js` receives the data via `app.js`.
3. **Then** all 5 charts render with real data:
    - **Sentiment Radar**: multi-axis emotional spectrum from `analysis_result.sentiment_scores`.
    - **Genre Trend Timeline**: historical and projected monthly trends (Line chart).
    - **Market Forecast**: Optimistic/Base/Pessimistic scenario projections with distinct line colors.
    - **YoY Growth Bar Chart**: year-over-year performance metrics (Bar chart).
    - **IP Scoring Leaderboard**: scatter/bar benchmarking input IP vs. catalog (brand colors).
4. **And** each chart panel animates in with 400ms ease-in entrance and 150ms stagger delay between panels (UX-DR7, UX-DR13).
5. **And** hovering any data point reveals a tooltip with agent attribution: "Data provided by Literary Analyzer" or "Forecast by Market Forecaster".
6. **And** all charts remain fully labeled with no truncated text on axes or legends.

## Tasks / Subtasks

- [x] Implement data mapping in `frontend/js/app.js`
  - [x] Extract `analysis_result` and `forecast_result` from `pipeline_done` event.
  - [x] Invoke chart update methods with staggered delays (`setTimeout`).
- [x] Implement chart updates in `frontend/js/charts.js`
  - [x] **Sentiment Radar**: Map `joy, tension, melancholy, hope, fear` to the Radar chart data points.
  - [x] **Genre Trend Timeline**: Use `analysis_result.genre` and generate/map timeline data (use realistic mock data if backend doesn't provide time-series yet).
  - [x] **Market Forecast**: Map `forecast_result.scenarios` to three line datasets (Optimistic, Base, Pessimistic). Use brand colors.
  - [x] **YoY Growth**: Map `forecast_result.yoy_growth_estimate` to a bar chart (e.g., current year vs projected next 2 years).
  - [x] **IP Scoring Leaderboard**: Map `forecast_result.ip_score` to a horizontal bar chart, including a few "Catalog Average" or "Top Performer" comparison bars.
- [x] Polish Animations & Tooltips
  - [x] Ensure `responsive: true` and `maintainAspectRatio: false` are set.
  - [x] Add `animation: { duration: 400, easing: 'easeInQuad' }` to chart configs.
  - [x] Implement tooltip callbacks to show agent attribution ("Data provided by Literary Analyzer" or "Forecast by Market Forecaster").

## Dev Notes

- **Separation of Concerns**: `app.js` is the orchestrator. It should receive the event and call the generic `updateChart` methods in `charts.js`. Avoid putting business logic or data extraction inside `charts.js`.
- **Chart.js v4+**: Ensure syntax is correct for v4. Tooltip callbacks and axis configurations have changed since v2/v3.
- **Brand Colors**: Use the array defined in Story 3.1: `#00d4ff` (Cyan), `#8b5cf6` (Purple), `#10b981` (Green), `#f59e0b` (Yellow), `#ef4444` (Red).
- **Responsive Layout**: Verify charts don't collapse when the window is resized. The `maintainAspectRatio: false` is critical because the containers (`.chart-panel`) have fixed or percentage-based heights.
- **Agent Attribution**: This is an academic requirement to show "how" the system knows things. Don't forget the tooltips!

### Project Structure Notes

- `frontend/js/charts.js`: Primary location for Chart.js configuration and update logic.
- `frontend/js/app.js`: Primary location for event handling and coordination.

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 3.2: 5-Chart Visualization Suite]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR7, UX-DR13]
- [Source: _bmad-output/planning-artifacts/architecture.md#Decision Impact Analysis — Chart.js contract]

## Dev Agent Record

### Agent Model Used

Gemini 3 Flash

### Debug Log References

### Completion Notes List

### File List

- `frontend/js/charts.js`
- `frontend/js/app.js`
- `frontend/css/styles.css`
