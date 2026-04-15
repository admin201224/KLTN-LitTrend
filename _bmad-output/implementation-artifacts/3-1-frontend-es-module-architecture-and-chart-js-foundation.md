# Story 3.1: Frontend ES Module Architecture & Chart.js Foundation

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer**,
I want the frontend split into 3 dedicated ES Module files (api.js, charts.js, app.js) with Chart.js wired up and brand color theme applied,
So that there is a clean separation of concerns and all 5 charts can be instantiated consistently before real data arrives.

## Acceptance Criteria

1. **Given** `frontend/index.html` loads the 3 module files via `<script type="module">`
2. **When** the page renders
3. **Then** `api.js` exports: WebSocket lifecycle methods, REST fetch wrappers, and an event emitter interface to `app.js`
4. **And** `charts.js` exports Chart.js instance management and `updateChart(type, data)` methods for each of the 5 chart types
5. **And** `app.js` wires DOM events to `api.js` calls to `charts.js` updates (no direct DOM manipulation in `api.js` or `charts.js`)
6. **And** all 5 Chart.js instances are initialized with empty/placeholder data using brand color array: `#00d4ff, #8b5cf6, #10b981, #f59e0b, #ef4444`
7. **And** every chart axis, legend, and data point has explicit labels in the Chart.js config (UX-DR13)

## Tasks / Subtasks

- [x] Refactor `frontend/js/api.js` (from Story 1.4 stub + Story 2.6 partial implementation)
  - [x] Consolidate all HTTP and WebSocket logic into this file — no network calls anywhere else
  - [x] `export async function startAnalysis(url, llmParams = {})` → `POST /api/v1/analyze`
  - [x] `export function connectWebSocket(threadId, onEvent)` → opens `ws://localhost:8000/ws/{threadId}`
  - [x] `export function disconnectWebSocket()` → closes WebSocket gracefully
  - [x] `export async function fetchHealthQdrant()` → `GET /api/v1/health/qdrant`, returns `{status}`
  - [x] `export async function fetchRuns()` → `GET /api/v1/runs` (stub — used in Story 4.1)
  - [x] `export async function fetchRun(runId)` → `GET /api/v1/runs/{runId}` (stub — used in Story 4.1)
  - [x] `export async function fetchCheckpoints(threadId)` → `GET /api/v1/checkpoints/{threadId}` (stub — Story 5.1)
  - [x] `export async function postReplay(payload)` → `POST /api/v1/replay` (stub — Story 5.2)
- [x] Refactor `frontend/js/charts.js` (from Story 1.4 stub)
  - [x] Load Chart.js via CDN import at top: `import Chart from 'https://cdn.jsdelivr.net/npm/chart.js@4/+esm'`
  - [x] Export `BRAND_COLORS = ['#00d4ff', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444']` constant
  - [x] Initialize all 5 Chart.js instances on module load, binding to canvas elements by ID:
    - `#chart-sentiment-radar` → Radar chart (empty datasets, axes: joy, tension, melancholy, hope, fear)
    - `#chart-genre-timeline` → Line chart (empty, x-axis: months, y-axis: trend score)
    - `#chart-market-forecast` → Line chart with 3 datasets (Optimistic/Base/Pessimistic, empty)
    - `#chart-yoy-growth` → Bar chart (empty, x-axis: years, y-axis: growth %)
    - `#chart-ip-leaderboard` → Bar chart (horizontal, empty, y-axis: IP titles, x-axis: score 0-10)
  - [x] All charts: `responsive: true`, `maintainAspectRatio: false`, dark theme (`color: '#e2e8f0'`, `grid: rgba(255,255,255,0.08)`)
  - [x] All charts: `plugins.legend.display: true`, `plugins.tooltip.enabled: true`
  - [x] `export function updateSentimentRadar(sentimentScores)` — maps `{joy, tension, melancholy, hope, fear}` to radar data
  - [x] `export function updateGenreTimeline(timelineData)` — updates line chart with historical + projected data
  - [x] `export function updateMarketForecast(scenarios)` — maps 3 `ScenarioForecast` objects to 3 line datasets
  - [x] `export function updateYoYGrowth(yoyData)` — updates bar chart
  - [x] `export function updateIpLeaderboard(ipScore, title)` — adds current IP to leaderboard bar chart
  - [x] `export function resetAllCharts()` — clears all chart data back to empty placeholder state
- [x] Refactor `frontend/js/app.js` (from Story 1.4 stub + Story 2.6 partial)
  - [x] Consolidate all DOM event wiring and UI state management here
  - [x] Import `* as api from './api.js'` and `* as charts from './charts.js'`
  - [x] `DOMContentLoaded`: call `api.fetchHealthQdrant()` → update `#qdrant-status-badge`
  - [x] App state object: `{ currentRunId, currentThreadId, analysisComplete, debugMode }`
  - [x] Wire "Run Analysis" button → validate URL input → `api.startAnalysis()` → `api.connectWebSocket()`
  - [x] Full `handleEvent(event)` dispatcher (from Story 2.6, now consolidated here):
    - `node_start` → highlight agent card
    - `agent_message` → append to agent log; detect cross-checking
    - `node_complete` → advance progress bar
    - `pipeline_done` → call all 5 `charts.update*()` functions with `event.content`; show success banner
    - `error` → show inline error banner
  - [x] Wire "New Analysis" button reset → `charts.resetAllCharts()`; reset progress bar; clear agent logs
- [x] Update `frontend/index.html` (from Story 1.4)
  - [x] Add canvas elements with correct IDs for all 5 charts inside `.chart-panel` divs:
    - `<canvas id="chart-sentiment-radar"></canvas>`
    - `<canvas id="chart-genre-timeline"></canvas>`
    - `<canvas id="chart-market-forecast"></canvas>`
    - `<canvas id="chart-yoy-growth"></canvas>`
    - `<canvas id="chart-ip-leaderboard"></canvas>`
  - [x] Each canvas wrapped in a `<div class="chart-panel">` with a `<h3>` title label
  - [x] Ensure `<script type="module" src="/js/app.js"></script>` is the only script tag (app.js imports api.js and charts.js)
- [ ] Manual verification
  - [ ] Open DevTools Console — confirm no JS errors on load
  - [ ] Confirm all 5 chart canvases render (even if empty/placeholder)
  - [ ] Confirm Chart.js brand color palette is applied to each chart's datasets

## Dev Notes

- **This story refactors stubs from Stories 1.4 and 2.6** — do not create parallel files; update the existing ones. The goal is to consolidate all the partial implementations from previous stories into production-quality ES Modules.

- **Chart.js CDN import (ES Module style):**
  ```javascript
  import Chart from 'https://cdn.jsdelivr.net/npm/chart.js@4/+esm';
  ```
  This loads Chart.js as a native ES Module — no `<script>` tag needed, no bundler needed. Verify version `4.x` is used (not v3 — API differs for some chart types).

- **Module responsibility boundary (strict):**
  | File | Allowed | NOT Allowed |
  |---|---|---|
  | `api.js` | `fetch()`, `WebSocket`, event dispatching | `document.*`, chart updates |
  | `charts.js` | `Chart` instances, canvas manipulation | `fetch()`, WebSocket, `document.*` outside canvas |
  | `app.js` | `document.*`, import from api/charts, UI state | Direct `fetch()`, WebSocket, Chart instantiation |

- **Chart.js global dark theme config** (set once at module level in `charts.js`):
  ```javascript
  Chart.defaults.color = '#e2e8f0';
  Chart.defaults.borderColor = 'rgba(255,255,255,0.08)';
  Chart.defaults.font.family = "'Inter', sans-serif";
  ```

- **Tooltip agent attribution (UX-DR13):** Each chart's tooltip `callbacks.label` should include agent attribution text. For charts with `forecast_result` data: `"Forecast by Market Forecaster"`. For charts with `analysis_result` data: `"Data provided by Literary Analyzer"`. Wire this in the `update*()` functions by setting `dataset.label` accordingly.

- **`pipeline_done` data mapping to charts:**
  | Chart | Data source field |
  |---|---|
  | Sentiment Radar | `analysis_result.sentiment_scores` → `{joy, tension, melancholy, hope, fear}` |
  | Genre Timeline | `analysis_result.genre` + synthesized month data (can be simulated for thesis) |
  | Market Forecast | `forecast_result.scenarios` → `[{label, revenue_potential, confidence}]` |
  | YoY Growth | `forecast_result.yoy_growth_estimate` → single value expanded to bar chart |
  | IP Leaderboard | `forecast_result.ip_score` → current IP; hardcode 2-3 catalog comparisons for thesis demo |

- **`maintainAspectRatio: false` is critical:** Chart panels use CSS `height` from `.chart-panel`. Without this flag, Chart.js overrides the container height and charts render incorrectly (known issue from previous iteraton of this project).

- **Stagger animation (UX-DR7):** Apply CSS `animation-delay` via JS when populating charts. After `pipeline_done`, call `charts.update*()` functions with `setTimeout` delays of 0ms, 150ms, 300ms, 450ms, 600ms for the 5 charts respectively.

### Project Structure Notes

- `frontend/js/api.js` — refactored from stubs in Stories 1.4 and 2.6
- `frontend/js/charts.js` — new full implementation (was stub in Story 1.4)
- `frontend/js/app.js` — refactored from stubs in Stories 1.4 and 2.6
- `frontend/index.html` — updated with 5 canvas elements

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Frontend Architecture — Module Responsibilities]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 3.1: Frontend ES Module Architecture & Chart.js Foundation]
- [Source: _bmad-output/planning-artifacts/epics.md#ARCH-9: 3 ES Module files]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR13: Chart brand colors and labels]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR7: Staggered entrance animation]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/js/api.js`
- `frontend/js/charts.js`
- `frontend/js/app.js`
