# Story 1.4: Static Dashboard Shell & CSS Design System

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want to open the dashboard in a browser and see the complete LitTrend AI visual shell — dark mode, glassmorphism panels, typography, and the live Qdrant status badge,
So that I can confirm the system is ready before running any analysis.

## Acceptance Criteria

1. **Given** the backend is running and user opens `http://localhost:8000`
2. **When** the page loads
3. **Then** the dark background (`#0d0f14`), glassmorphism panel cards, Inter font (UI text), and JetBrains Mono font (log areas) are all rendering correctly
4. **And** all CSS custom properties are defined in `frontend/css/styles.css`: color tokens, glass tokens, spacing scale (`--space-xs` through `--space-3xl`), and type scale (`--text-xs` through `--text-3xl`)
5. **And** the 6 core CSS component classes render visually: `glass-card`, `agent-badge`, `status-pill`, `chart-panel`, `agent-log`, `btn-primary` / `btn-export`
6. **And** the "Qdrant: Connected" (green + icon) or "Qdrant: Disconnected" (red + icon) `status-pill` is visible in the header and updates based on `GET /api/v1/health/qdrant`
7. **And** all interactive elements have a visible 2px cyan (`#00d4ff`) focus outline on keyboard tab navigation
8. **And** the page respects `prefers-reduced-motion` — all CSS animations are disabled when the OS setting is active

## Tasks / Subtasks

- [x] Create `frontend/index.html`
  - [x] HTML5 semantic shell: `<header>`, `<main>`, `<section>` landmarks
  - [x] Load Google Fonts: Inter (400, 500, 600) and JetBrains Mono (400)
  - [x] Link `<link rel="stylesheet" href="/css/styles.css">`
  - [x] Script tags with `type="module"` for `js/api.js`, `js/charts.js`, `js/app.js`
  - [x] Header containing: LitTrend AI logo/title, Qdrant status badge (`status-pill` with id `qdrant-status-badge`), Debug Mode toggle button
  - [x] Hero section: centered, min-height 380px, radial gradient background, URL input, "Run Analysis" CTA button
  - [x] Agent Activity Panel: 3 agent card placeholders (Scraper, Analyzer, Forecaster), global progress bar
  - [x] Results section: 5 chart panel placeholders + Executive Summary card placeholders (hidden until analysis complete)
  - [x] Debate History tab and Time Travel section placeholders
- [x] Create `frontend/css/styles.css` — CSS design token system
  - [x] **Color tokens:** `--color-bg-primary: #0d0f14`, `--color-bg-secondary: #13151c`, `--color-accent-cyan: #00d4ff`, `--color-accent-purple: #8b5cf6`, `--color-accent-gradient`
  - [x] **Glass tokens:** `--glass-bg: rgba(255,255,255,0.04)`, `--glass-border: rgba(255,255,255,0.08)`, `--glass-blur: blur(12px)`
  - [x] **Text scale:** `--text-xs: 11px`, `--text-sm: 13px`, `--text-base: 15px`, `--text-md: 17px`, `--text-lg: 20px`, `--text-xl: 26px`, `--text-3xl: 36px`
  - [x] **Spacing scale:** `--space-xs`, `--space-sm`, `--space-md`, `--space-lg`, `--space-xl`, `--space-2xl`, `--space-3xl`
  - [x] **Typography:** font-family tokens for UI (`Inter`) and mono (`JetBrains Mono`)
  - [x] **Component class: `glass-card`** — `background: var(--glass-bg)`, `border: 1px solid var(--glass-border)`, `backdrop-filter: var(--glass-blur)`, `border-radius: 12px`
  - [x] **Component class: `agent-badge`** — color-coded pill with role name (Scraper=`#3b82f6`, Analyzer=`#00d4ff`, Forecaster=`#8b5cf6`)
  - [x] **Component class: `status-pill`** — green for connected, red for disconnected, uses color + icon (not color alone per WCAG)
  - [x] **Component class: `chart-panel`** — Chart.js branded wrapper panel
  - [x] **Component class: `agent-log`** — scrolling monospace terminal with `overflow-y: auto`, `font-family: var(--font-mono)`
  - [x] **Component classes: `btn-primary` / `btn-export`** — gradient/glow CTAs with hover transition and pulse animation on `btn-export`
  - [x] **Focus ring:** `outline: 2px solid var(--color-accent-cyan); outline-offset: 2px` on `:focus-visible` for all interactive elements
  - [x] **`prefers-reduced-motion`:** wrap all `@keyframes` and `transition` with `@media (prefers-reduced-motion: no-preference)` to disable when OS setting active
- [x] Create minimal `frontend/js/api.js`, `frontend/js/charts.js`, `frontend/js/app.js` stubs
  - [x] Each file as ES Module with empty `export {}` at minimum so `<script type="module">` doesn't 404
  - [x] `app.js`: on DOMContentLoaded, fetch `GET /api/v1/health/qdrant` and update `#qdrant-status-badge` text/color
- [x] Mount `frontend/` as StaticFiles in `backend/main.py`
  - [x] `app.mount("/", StaticFiles(directory="frontend", html=True), name="static")`
  - [x] Ensure `index.html` loads at `http://localhost:8000`
- [x] Manual verification checklist
  - [x] Open DevTools; confirm no 404s for fonts, CSS, JS
  - [x] Tab through all interactive elements; confirm cyan focus ring is visible on each
  - [x] Enable OS "Reduce Motion"; confirm no animations play
  - [x] Stop Qdrant Docker container; confirm badge shows "Qdrant: Disconnected" (red, with icon)
  - [x] Start Qdrant Docker container; reload; confirm badge shows "Qdrant: Connected" (green, with icon)

## Dev Notes

- **Do NOT use TailwindCSS or any utility framework.** The architecture mandates a single `styles.css` with CSS custom properties (design tokens). All styling must use these tokens — no hardcoded color hex values outside of the `:root` token definitions.
- **Existing HTML starting point:** The project has `littrend-ai/frontend/index.html` already created from UX design directions (`ux-design-directions.html` at `_bmad-output/planning-artifacts/`). Review it for layout reference, but migrate/rewrite to comply with the ES Module architecture (`api.js`, `charts.js`, `app.js`) and the token system defined in this story.
- **Chart.js initialization is NOT in scope for this story.** Chart panel placeholders only. Full chart wiring is Story 3.1.
- **StaticFiles mount:** `html=True` is critical — it enables FastAPI to serve `index.html` for `/` without an explicit route. The `frontend/` directory path must be relative to where `uv run fastapi dev` is executed (project root).
- **Qdrant status polling:** The `app.js` stub only needs to call the health endpoint once on page load for this story. Periodic polling/auto-refresh is not required until later stories.
- **Agent cards color spec (do not deviate):**
  - Scraper → `#3b82f6` (blue)
  - Analyzer → `#00d4ff` (cyan)
  - Forecaster → `#8b5cf6` (purple)
- **Chart brand color array** (define as a JS constant in `charts.js` stub for future use): `['#00d4ff', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444']`
- **Accessibility:** NFR requirement via UX-DR12 — all text/background combos must meet WCAG AA (4.5:1 ratio). Dark palette on `#0d0f14` with white text should easily pass. Use color + icon together on all status indicators (never color alone).

### Project Structure Notes

- Frontend files live in `frontend/` at project root: `frontend/index.html`, `frontend/css/styles.css`, `frontend/js/api.js`, `frontend/js/charts.js`, `frontend/js/app.js`
- Backend StaticFiles mount must serve the `frontend/` directory — add mount in `backend/main.py`
- Alignment: ARCH-9, UX-DR1, UX-DR2, UX-DR3, UX-DR4, UX-DR5

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Frontend Architecture]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.4: Static Dashboard Shell & CSS Design System]
- [Source: _bmad-output/planning-artifacts/epics.md#UX Design Requirements: UX-DR1 through UX-DR5, UX-DR12]
- [Source: _bmad-output/planning-artifacts/ux-design-specification.md — design token reference]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `frontend/index.html`
- `frontend/css/styles.css`
- `frontend/js/api.js`
- `frontend/js/charts.js`
- `frontend/js/app.js`
- `backend/main.py`
