---
stepsCompleted: [step-01-validate-prerequisites, step-02-design-epics, step-03-create-stories]
inputDocuments:
  - _bmad-output/planning-artifacts/prd.md
  - _bmad-output/planning-artifacts/architecture.md
  - _bmad-output/planning-artifacts/ux-design-specification.md
---

# LitTrend AI - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for LitTrend AI, decomposing the requirements from the PRD, UX Design, and Architecture into implementable stories.

## Requirements Inventory

### Functional Requirements

FR1: The system accepts a novel URL (Wattpad, AO3, etc.) or direct text input to initiate the analysis pipeline.
FR2: The Scraper Agent fetches textual content from the input URL, respecting robots.txt rules and applying rate limiting.
FR3: The Analyzer Agent processes scraped content to extract genre, sentiment, themes, and writing style metadata.
FR4: The Forecaster Agent synthesizes Analyzer output to produce a structured commercial potential forecast (Optimistic/Base/Pessimistic scenarios).
FR5: A Cyclic Logic mechanism enables Agents to challenge each other's conclusions, with a hard-coded circuit breaker (max_retries) preventing infinite loops.
FR6: The system streams real-time agent events to the frontend via WebSocket during the "Run Analysis" modal interaction.
FR7: The dashboard renders the full 5-chart visualization suite: Sentiment Radar, Genre Trend Timeline, Market Forecast, YoY Growth Bar Chart, and IP Scoring Leaderboard.
FR8: Debate History (all agent messages) is persisted and rendered as "Chat bubble" UI after pipeline completion.
FR9: Time Travel feature allows restoring a LangGraph checkpoint and re-running from a specific node with modified parameters.
FR10: The system exports analysis results as a downloadable PDF report (and optionally CSV).
FR11: A live "Qdrant: Connected" status badge queries the /health/qdrant endpoint and reflects real-time connectivity.
FR12: Executive Summary Cards display AI-generated Findings and Strategic Recommendations upon analysis completion.

### NonFunctional Requirements

NFR1: Full pipeline runtime (50k word analysis, input to report) must complete in < 300 seconds.
NFR2: Model Tiering required: ~85% of tasks (scraping, chunking, embedding) use local SLM (all-MiniLM-L6-v2), only Forecaster synthesis uses Frontier LLM — achieving >60% inference cost reduction.
NFR3: LangSmith integration provides 100% observability of all agent-to-agent communication paths.
NFR4: Hallucination Mitigation: 0% infinite agent debate loops due to hard-coded max_retries circuit breakers.
NFR5: Reproducibility: Every run persists all LLM parameters (Temperature, Top_P, System Prompt Version) for academic transparency.
NFR6: Stateful Replay: Rewind and re-run specific LangGraph nodes without data corruption or redundant Qdrant ingestion calls.
NFR7: Fair Use Compliance: Scraper must never output verbatim novel text in reports; only analytical excerpts and derived metadata.
NFR8: Data Integrity: Qdrant ingestion pipeline must sanitize input documents to prevent data poisoning of the RAG knowledge base.

### Additional Requirements

- [ARCH-1] Project bootstrap: uv init, install all dependencies (langgraph, fastapi, qdrant-client, sentence-transformers, pydantic-settings, langsmith), establish layered folder structure (api/, services/, agents/, graph/).
- [ARCH-2] Core configuration: config.py with pydantic-settings; .env.example committed; fail-fast validation at startup for missing API keys.
- [ARCH-3] LangGraph state schema (state.py) must be fully defined BEFORE any agent node is implemented — it is the foundational contract.
- [ARCH-4] RAG Service: rag.py with all-MiniLM-L6-v2 local embedder, 512-token chunking strategy, and Qdrant upsert pipeline.
- [ARCH-5] SQLite checkpointer via LangGraph SqliteSaver for graph state persistence and Time-Travel replay support.
- [ARCH-6] SQLite run metadata store (data/runs.db): records run_id, input_hash, LLM params, prompt_version, token counts per node — must be written BEFORE pipeline starts.
- [ARCH-7] WebSocket endpoint (/ws/{thread_id}) must stream LangGraph astream_events v2 to the frontend with the defined event schema.
- [ARCH-8] Full REST API surface: POST /api/v1/analyze, GET /api/v1/runs, GET /api/v1/runs/{run_id}, GET /api/v1/checkpoints/{thread_id}, POST /api/v1/replay, GET /api/v1/health/qdrant.
- [ARCH-9] Frontend: 3 dedicated ES Module files (api.js, charts.js, app.js) + index.html; no bundler required.
- [ARCH-10] Model router (model_router.py): routes tasks to SLM or Frontier LLM based on task type classification.
- [ARCH-11] Report module (report.py): PDF export using html2pdf.js capturing only the results section; optional CSV export.
- [ARCH-12] Qdrant runs via Docker: docker run -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant.
- [ARCH-13] LangSmith tracing configured in observability.py; all LangGraph nodes emit structured traces.

### UX Design Requirements

UX-DR1: Full CSS design token system in styles.css: --color-bg-primary (#0d0f14), --color-bg-secondary (#13151c), --color-accent-cyan (#00d4ff), --color-accent-purple (#8b5cf6), --color-accent-gradient, glass tokens (--glass-bg: rgba(255,255,255,0.04), --glass-border, --glass-blur: blur(12px)), text and spacing scale tokens.
UX-DR2: Typography system: Google Fonts loaded (Inter for UI, JetBrains Mono for agent logs); 7-level type scale tokens (--text-xs: 11px through --text-3xl: 36px); line-height tokens for body, headings, and mono.
UX-DR3: 6 core CSS component classes implemented: glass-card (glassmorphism panel), agent-badge (color-coded role indicator), status-pill (system health badge), chart-panel (Chart.js branded wrapper), agent-log (scrolling monospace terminal), btn-primary / btn-export (gradient/glow CTAs).
UX-DR4: Hero section: min-height 380px, centered, radial gradient background; glowing text input with placeholder "Paste a Wattpad, AO3, or novel URL here..."; gradient "Run Analysis" CTA button with subtle pulse animation.
UX-DR5: Agent Activity Panel: 3 sequential agent cards (Scraper=Blue #3b82f6, Analyzer=Cyan #00d4ff, Forecaster=Purple #8b5cf6) each showing agent name, role icon, current action, and live monospace log stream; global progress bar 0–100%.
UX-DR6: Cyclic Logic visual indicator: when Analyzer and Forecaster are cross-checking, both cards highlight simultaneously with a "cross-checking" badge visible between them.
UX-DR7: Dashboard chart panels animate in with staggered entrance (150ms delay per panel) as data arrives from the backend.
UX-DR8: Completion state: success banner "Analysis Complete - X agents, Y sources processed"; "Export PDF Report" button pulses once; "Run Analysis" button shifts to secondary "New Analysis" style.
UX-DR9: Debate History tab: agent messages rendered as chat bubbles with per-agent avatar icon and role color; scrollable; accessible after pipeline completes.
UX-DR10: Time Travel UI: displays list of persisted LangGraph checkpoints; user selects checkpoint; configures params; triggers POST /api/v1/replay; results render in same dashboard.
UX-DR11: "Developer / Debug Mode" toggle in header: switches layout from Editorial Flow (single column) to Split Intelligence (65/35 fixed split — analytics left, agent panel right, both independently scrollable).
UX-DR12: Accessibility: all text/background combos meet WCAG AA (4.5:1 minimum); visible 2px cyan focus outline on all interactive elements; prefers-reduced-motion media query respected; status states use color + icon (not color alone).
UX-DR13: All 5 Chart.js charts share brand color array (#00d4ff, #8b5cf6, #10b981, #f59e0b, #ef4444); every axis, legend, and data point labeled; chart entrance animations 400ms ease-in; chart hover reveals agent attribution tooltip.
UX-DR14: PDF export: html2pdf.js captures results section only (excludes hero and processing panels); exported PDF matches on-screen visual identity (dark background, brand colors).

### FR Coverage Map

| FR | Epic | Description |
|---|---|---|
| FR1 | Epic 2 | Input URL/text triggers analysis pipeline |
| FR2 | Epic 2 | Scraper Agent fetches content from URL |
| FR3 | Epic 2 | Analyzer Agent processes content for genre/sentiment/themes |
| FR4 | Epic 2 | Forecaster Agent produces commercial potential forecast |
| FR5 | Epic 2 | Cyclic Logic mechanism with circuit breaker (max_retries) |
| FR6 | Epic 2 | WebSocket real-time agent event streaming |
| FR7 | Epic 3 | 5-chart visualization suite rendered on dashboard |
| FR8 | Epic 4 | Debate History persisted and rendered as Chat bubble UI |
| FR9 | Epic 5 | Time Travel checkpoint selection and pipeline replay |
| FR10 | Epic 3 | PDF/CSV report export |
| FR11 | Epic 1 | Qdrant live "Connected" status badge |
| FR12 | Epic 3 | Executive Summary Cards (Findings & Recommendations) |

## Epic List

### Epic 1: Foundation & Operational Infrastructure
Users and operators can start the full LitTrend AI system locally — backend, Qdrant vector DB, and a working dashboard shell — with live system health visible via the "Qdrant: Connected" badge and the complete CSS design system rendering correctly.
**FRs covered:** FR11
**Arch reqs:** ARCH-1, ARCH-2, ARCH-3, ARCH-12, ARCH-13
**UX reqs:** UX-DR1, UX-DR2, UX-DR3

### Epic 2: Core Analysis Pipeline (Scrape → Analyze → Forecast)
Users can paste a novel URL, click "Run Analysis", and watch three AI agents (Scraper, Analyzer, Forecaster) work in real time via WebSocket streaming — including Cyclic Logic debate — producing the raw analysis result.
**FRs covered:** FR1, FR2, FR3, FR4, FR5, FR6
**Arch reqs:** ARCH-4, ARCH-5, ARCH-6, ARCH-7, ARCH-8 (POST /analyze, /ws), ARCH-10
**UX reqs:** UX-DR4, UX-DR5, UX-DR6

### Epic 3: Results Dashboard & Visualization
Users see the full 5-chart analysis suite and Executive Summary Cards after pipeline completion, and can export a professionally branded PDF report to share or present.
**FRs covered:** FR7, FR10, FR12
**Arch reqs:** ARCH-9, ARCH-11
**UX reqs:** UX-DR7, UX-DR8, UX-DR13, UX-DR14

### Epic 4: Transparency & Audit Layer (Debate History)
Users and academic evaluators can review the complete agent debate log as a readable Chat bubble history after analysis, proving AI reasoning transparency and supporting the multi-agent architecture defense.
**FRs covered:** FR8
**Arch reqs:** ARCH-8 (GET /runs, GET /runs/{run_id})
**UX reqs:** UX-DR9, UX-DR11

### Epic 5: Time Travel & Reproducibility
Researchers can select a past LangGraph checkpoint, modify LLM parameters, and re-run a specific pipeline node without re-scraping — enabling academic reproducibility and cost-efficient experimentation.
**FRs covered:** FR9
**Arch reqs:** ARCH-5, ARCH-6, ARCH-8 (GET /checkpoints, POST /replay)
**UX reqs:** UX-DR10

---

## Epic 1: Foundation & Operational Infrastructure

Users and operators can start the full LitTrend AI system locally — backend, Qdrant vector DB, and a working dashboard shell — with live system health visible via the "Qdrant: Connected" badge and the complete CSS design system rendering correctly.

### Story 1.1: Project Bootstrap & Environment Setup

As a **developer/operator**,
I want a fully initialized project with all dependencies installed, folder structure established, and a validated startup sequence,
So that I can start the backend and all services with a single command and confirm the system is operational.

**Acceptance Criteria:**

**Given** the developer clones the repo and copies `.env.example` to `.env` with valid API keys
**When** they run `docker run -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant` then `uv run fastapi dev backend/main.py`
**Then** the FastAPI server starts successfully on port 8000 with no errors
**And** `GET /api/v1/health/qdrant` returns `{"status": "connected"}` (HTTP 200)
**And** startup logs confirm all env vars (OPENAI_API_KEY, LANGSMITH_API_KEY, QDRANT_URL, etc.) are loaded and validated via pydantic-settings
**And** if any required env var is missing, the server exits immediately with a clear error message (fail-fast)
**And** the layered folder structure exists: `backend/app/api/`, `backend/app/services/`, `backend/app/agents/`, `backend/app/graph/`

### Story 1.2: LangGraph State Schema Definition

As a **developer**,
I want a fully typed LangGraph state schema defined in `state.py`,
So that all agent nodes have a single, authoritative contract for reading and writing shared state — preventing integration errors downstream.

**Acceptance Criteria:**

**Given** `backend/app/graph/state.py` exists
**When** a developer imports `AnalysisState` from it
**Then** the TypedDict/dataclass includes all required fields: `input_url`, `raw_text`, `chunks`, `analysis_result`, `forecast_result`, `debate_messages`, `run_id`, `thread_id`, `token_counts`, `model_used`, `llm_params`
**And** the schema can be instantiated with only `input_url` provided (all other fields default to None or empty collections)
**And** `backend/app/graph/graph.py` imports `AnalysisState` and the application starts without errors
**And** the schema is documented with inline comments explaining each field's purpose

### Story 1.3: LangSmith Observability Integration

As a **developer/researcher**,
I want LangSmith tracing configured and active for all LangGraph operations,
So that 100% of agent-to-agent communication paths are observable and traceable in the LangSmith dashboard.

**Acceptance Criteria:**

**Given** `LANGSMITH_API_KEY` and `LANGCHAIN_PROJECT` are set in `.env`
**When** the FastAPI server starts
**Then** `backend/app/core/observability.py` initializes LangSmith tracing with no errors
**And** a test LangGraph invocation produces a visible trace in the LangSmith UI under the configured project name
**And** if `LANGSMITH_API_KEY` is absent, the server still starts but logs a WARNING: "LangSmith tracing disabled — set LANGSMITH_API_KEY to enable"
**And** tracing does not add more than 2 seconds to cold-start time

### Story 1.4: Static Dashboard Shell & CSS Design System

As a **user**,
I want to open the dashboard in a browser and see the complete LitTrend AI visual shell — dark mode, glassmorphism panels, typography, and the live Qdrant status badge,
So that I can confirm the system is ready before running any analysis.

**Acceptance Criteria:**

**Given** the backend is running and user opens `http://localhost:8000`
**When** the page loads
**Then** the dark background (`#0d0f14`), glassmorphism panel cards, Inter font (UI text), and JetBrains Mono font (log areas) are all rendering correctly
**And** all CSS custom properties are defined in `styles.css`: color tokens, glass tokens, spacing scale (--space-xs through --space-3xl), and type scale (--text-xs through --text-3xl)
**And** the 6 core CSS component classes render visually: `glass-card`, `agent-badge`, `status-pill`, `chart-panel`, `agent-log`, `btn-primary` / `btn-export`
**And** the "Qdrant: Connected" (green + icon) or "Qdrant: Disconnected" (red + icon) `status-pill` is visible in the header and updates based on `GET /api/v1/health/qdrant`
**And** all interactive elements have a visible 2px cyan (`#00d4ff`) focus outline on keyboard tab navigation
**And** the page respects `prefers-reduced-motion` — all CSS animations are disabled when the OS setting is active

---

## Epic 2: Core Analysis Pipeline (Scrape → Analyze → Forecast)

Users can paste a novel URL, click "Run Analysis", and watch three AI agents (Scraper, Analyzer, Forecaster) work in real time via WebSocket streaming — including Cyclic Logic debate — producing the raw analysis result.

### Story 2.1: RAG Service & Content Ingestion Pipeline

As a **developer**,
I want a working RAG service that chunks text from a URL, embeds it with local MiniLM, and stores vectors in Qdrant,
So that agent nodes have a reliable, clean knowledge base to query without any external embedding API calls.

**Acceptance Criteria:**

**Given** Qdrant is running on port 6333 and `rag.py` is implemented
**When** `ingest(url, run_id)` is called with a valid novel URL
**Then** the raw text is fetched, cleaned, and chunked into segments of ~512 tokens
**And** verbatim novel text is NOT stored as-is — only chunks with source metadata are embedded (NFR7 compliance)
**And** vectors are upserted into a Qdrant collection namespaced by `run_id` (isolated per run)
**And** `all-MiniLM-L6-v2` is used exclusively for embedding (zero OpenAI embedding calls)
**And** if the URL violates `robots.txt`, ingestion raises a `RobotsDisallowedError` and no content is stored

### Story 2.2: Model Router & Run Metadata Store

As a **developer**,
I want a model router that dispatches tasks to SLM or Frontier LLM based on task type, and a run metadata store that records all LLM parameters before the pipeline starts,
So that Model Tiering is enforced and every run is reproducible with a full audit trail.

**Acceptance Criteria:**

**Given** `model_router.py` and `run_store.py` are implemented
**When** a new analysis run is created with `run_id`, `input_url`, and `llm_params` (temperature, top_p, prompt_version)
**Then** `run_store.py` writes a record to `data/runs.db` BEFORE the pipeline executes (NFR5)
**And** `model_router.get_model("extraction")` returns the SLM client; `model_router.get_model("synthesis")` returns the Frontier LLM client
**And** scraping and chunking tasks NEVER invoke the Frontier LLM API (NFR2)
**And** each node's token count is appended to the run record in `runs.db` upon node completion

### Story 2.3: Scraper Agent Node

As a **user**,
I want the Scraper Agent to fetch and structure content from my input URL,
So that downstream agents have clean, chunked text data to analyze without any manual preprocessing.

**Acceptance Criteria:**

**Given** a valid novel URL is submitted and the RAG service is operational
**When** the Scraper node executes within the LangGraph pipeline
**Then** it calls `rag.ingest(url, run_id)` and emits a WebSocket event: `{"type": "node_complete", "agent": "scraper", "content": "Scraped X chunks", ...}`
**And** `AnalysisState.raw_text` and `AnalysisState.chunks` are populated in graph state
**And** the node's token count is recorded to the run metadata store
**And** if scraping fails (network error, robots.txt block), a `{"type": "error", "agent": "scraper", ...}` event is emitted and the pipeline halts with a user-readable error message

### Story 2.4: Analyzer Agent Node

As a **user**,
I want the Literary Analyzer Agent to extract genre, sentiment, themes, and writing style from the scraped content,
So that I receive structured analytical insights — not a black-box opinion.

**Acceptance Criteria:**

**Given** `AnalysisState.chunks` is populated from the Scraper node
**When** the Analyzer node executes
**Then** it queries the Qdrant RAG collection using the SLM for contextual extraction (no Frontier LLM calls)
**And** it produces a structured `analysis_result`: `genre`, `sentiment_scores` (multi-axis), `themes` (list), `writing_style` summary
**And** it emits: `{"type": "node_complete", "agent": "analyzer", "model_used": "SLM", ...}`
**And** `AnalysisState.analysis_result` is populated and accessible to the Forecaster node
**And** if analysis confidence is below threshold, the node sets `low_confidence: true` in the result to trigger Cyclic debate

### Story 2.5: Forecaster Agent with Cyclic Logic Circuit Breaker

As a **user**,
I want the Forecaster Agent to synthesize commercial potential predictions with a Cyclic debate mechanism that challenges assumptions — but never loops infinitely,
So that I receive a trustworthy, debated forecast with a hard safety guarantee against runaway AI loops.

**Acceptance Criteria:**

**Given** `AnalysisState.analysis_result` is populated
**When** the Forecaster node executes
**Then** it uses the Frontier LLM to synthesize `forecast_result` with Optimistic/Base/Pessimistic scenarios and confidence scores
**And** if `low_confidence: true`, the Cyclic Logic mechanism triggers: Forecaster challenges Analyzer's conclusion and Analyzer may revise
**And** the Cyclic debate has a hard `max_retries = 3` circuit breaker — after 3 cycles the last result is accepted unconditionally (NFR4)
**And** each debate turn is appended to `AnalysisState.debate_messages` with agent name, content, and timestamp
**And** the Forecaster emits: `{"type": "node_complete", "agent": "forecaster", "model_used": "frontier", ...}`
**And** total pipeline execution time for a 50k word input is logged and must remain under 300 seconds (NFR1)

### Story 2.6: WebSocket Streaming & Analysis API Endpoint

As a **user**,
I want to click "Run Analysis" and see all agent events stream into the Agent Activity Panel in real time,
So that I can watch the AI team work live — with agent cards, progress bar, and Cyclic Logic visual cues — instead of staring at a spinner.

**Acceptance Criteria:**

**Given** the hero section input has a valid URL and user clicks "Run Analysis"
**When** `POST /api/v1/analyze` is called with `{"url": "..."}`
**Then** the API returns `{"run_id": "...", "thread_id": "..."}` (HTTP 202) immediately without blocking
**And** the frontend connects to `WebSocket /ws/{thread_id}` and receives `node_start`, `agent_message`, `node_complete`, and `pipeline_done` events in the defined schema
**And** the Agent Activity Panel renders 3 sequential agent cards (Scraper=Blue #3b82f6, Analyzer=Cyan #00d4ff, Forecaster=Purple #8b5cf6) with live monospace log streams
**And** the global progress bar advances 0% → 33% → 66% → 100% as each agent node completes
**And** when Cyclic Logic is active, both Analyzer and Forecaster cards highlight simultaneously with a "cross-checking" badge between them (UX-DR6)
**And** WebSocket disconnection or errors result in a `{"type": "error", ...}` event; the frontend displays an inline error banner (not a blocking modal)

---

## Epic 3: Results Dashboard & Visualization

Users see the full 5-chart analysis suite and Executive Summary Cards after pipeline completion, and can export a professionally branded PDF report to share or present.

### Story 3.1: Frontend ES Module Architecture & Chart.js Foundation

As a **developer**,
I want the frontend split into 3 dedicated ES Module files (api.js, charts.js, app.js) with Chart.js wired up and brand color theme applied,
So that there is a clean separation of concerns and all 5 charts can be instantiated consistently before real data arrives.

**Acceptance Criteria:**

**Given** `frontend/index.html` loads the 3 module files via `<script type="module">`
**When** the page renders
**Then** `api.js` exports: WebSocket lifecycle methods, REST fetch wrappers, and an event emitter interface to `app.js`
**And** `charts.js` exports Chart.js instance management and `updateChart(type, data)` methods for each of the 5 chart types
**And** `app.js` wires DOM events to `api.js` calls to `charts.js` updates (no direct DOM manipulation in `api.js` or `charts.js`)
**And** all 5 Chart.js instances are initialized with empty/placeholder data using brand color array: `#00d4ff, #8b5cf6, #10b981, #f59e0b, #ef4444`
**And** every chart axis, legend, and data point has explicit labels in the Chart.js config (UX-DR13)

### Story 3.2: 5-Chart Visualization Suite

As a **user**,
I want to see the full 5-chart analysis suite populate with real data after the pipeline completes,
So that I can visually understand the IP's sentiment profile, genre trends, commercial forecast, YoY growth, and competitive positioning at a glance.

**Acceptance Criteria:**

**Given** the pipeline has emitted `pipeline_done` with `forecast_result` and `analysis_result` as JSON payload
**When** `charts.js` receives the data via `app.js`
**Then** all 5 charts render with real data:
  - Sentiment Radar: multi-axis emotional spectrum from `analysis_result.sentiment_scores`
  - Genre Trend Timeline: historical and projected monthly trends (Line chart)
  - Market Forecast: Optimistic/Base/Pessimistic scenario projections with distinct line colors
  - YoY Growth Bar Chart: year-over-year performance metrics (Bar chart)
  - IP Scoring Leaderboard: scatter/bar benchmarking input IP vs. catalog (brand colors)
**And** each chart panel animates in with 400ms ease-in entrance and 150ms stagger delay between panels (UX-DR7, UX-DR13)
**And** hovering any data point reveals a tooltip with agent attribution: "Data provided by Literary Analyzer" or "Forecast by Market Forecaster"
**And** all charts remain fully labeled with no truncated text on axes or legends

### Story 3.3: Executive Summary Cards

As a **user**,
I want to see Executive Summary Cards showing AI-generated Findings and Strategic Recommendations after analysis completes,
So that I can immediately grasp the key insights without reading through every chart in detail.

**Acceptance Criteria:**

**Given** the pipeline has completed and `forecast_result` contains structured findings
**When** the dashboard results section renders
**Then** two `glass-card` panels appear: "Key Findings" and "Strategic Recommendations"
**And** each card is populated with AI-generated text from `forecast_result.findings` and `forecast_result.recommendations`
**And** a success banner displays: "Analysis Complete — 3 agents, [X] sources processed" (UX-DR8)
**And** the "Run Analysis" button transitions to a secondary-styled "New Analysis" button (UX-DR8)
**And** the "Export PDF Report" `btn-export` appears prominently and pulses once with a glow animation (UX-DR8)

### Story 3.4: PDF Report Export

As a **user**,
I want to click "Export PDF Report" and download a professionally branded PDF containing all charts and summary cards,
So that I can share the analysis with stakeholders or submit it as evidence in an IP acquisition decision.

**Acceptance Criteria:**

**Given** the analysis results section is fully populated and user clicks "Export PDF Report"
**When** html2pdf.js executes the export
**Then** a PDF file downloads named `littrend-report-{run_id}.pdf`
**And** the PDF captures ONLY the results section (charts + summary cards) — hero input and agent activity panel are excluded (UX-DR14)
**And** the exported PDF uses dark background (`#0d0f14`) and brand colors matching the on-screen visual identity (UX-DR14)
**And** all 5 charts are fully rendered (not blank) in the exported PDF
**And** the export completes in under 10 seconds for a standard analysis result

---

## Epic 4: Transparency & Audit Layer (Debate History)

Users and academic evaluators can review the complete agent debate log as a readable Chat bubble history after analysis, proving AI reasoning transparency and supporting the multi-agent architecture defense.

### Story 4.1: Run History API & Persistence

As a **developer**,
I want GET /api/v1/runs and GET /api/v1/runs/{run_id} endpoints that return all past run metadata and full debate messages,
So that the frontend can list every analysis run and retrieve complete agent conversation logs for any selected run.

**Acceptance Criteria:**

**Given** at least one completed analysis run exists in data/runs.db
**When** GET /api/v1/runs is called
**Then** it returns an array of run summaries: [{run_id, input_url, created_at, status, agent_count, sources_processed}] (HTTP 200)
**And** when GET /api/v1/runs/{run_id} is called, it returns full run detail including debate_messages array: [{agent, content, timestamp, model_used}]
**And** if run_id does not exist, the endpoint returns HTTP 404 with {"detail": "Run not found", "code": "RUN_NOT_FOUND"}
**And** the debate_messages array is ordered chronologically by timestamp
**And** both endpoints respond in under 500ms for up to 100 stored runs

### Story 4.2: Debate History Chat Bubble UI

As a **user** (or academic evaluator),
I want to open a "Debate History" tab and see all agent messages as a chat bubble conversation — each bubble clearly attributed to its agent with distinct colors and avatar icons,
So that I can follow exactly how the AI team reasoned and arrived at its conclusion — proving the system is not a black box.

**Acceptance Criteria:**

**Given** an analysis run has completed and debate_messages contains at least one entry
**When** the user opens the "Debate History" tab
**Then** each message renders as a chat bubble with: agent avatar icon, agent name label in role color (Scraper=Blue, Analyzer=Cyan, Forecaster=Purple), message content, and timestamp in muted --text-xs style
**And** bubbles are ordered chronologically (oldest top, newest bottom) and the log is scrollable
**And** Cyclic debate turns are distinguished by a divider: "Cross-check Round [N]" between each debate cycle
**And** the tab is accessible after pipeline completion without a page reload
**And** if no Cyclic debate occurred, a message shows: "Agents reached consensus on first pass — no debate required"

### Story 4.3: Developer / Debug Mode Toggle

As a **developer** or **academic evaluator**,
I want a "Debug Mode" toggle in the header that switches the layout to a split-screen view — analytics dashboard left, agent panel always visible right,
So that I can demonstrate the multi-agent architecture with both output data and agent reasoning simultaneously visible during a thesis defense.

**Acceptance Criteria:**

**Given** the dashboard is in default Editorial Flow (single-column) layout
**When** the user clicks the "Debug Mode" toggle in the header
**Then** the layout switches to a 65/35 fixed split: analytics panels (left 65%) and Agent Activity / Debate History (right 35%, independently scrollable) — UX-DR11
**And** the toggle label changes to "Exit Debug Mode" with a distinct active style
**And** clicking "Exit Debug Mode" restores the single-column Editorial Flow layout
**And** the layout switch animation completes in under 300ms with a smooth CSS transition
**And** the debug toggle state persists across page refresh via localStorage

---

## Epic 5: Time Travel & Reproducibility

Researchers can select a past LangGraph checkpoint, modify LLM parameters, and re-run a specific pipeline node without re-scraping — enabling academic reproducibility and cost-efficient experimentation.

### Story 5.1: LangGraph Checkpoint API & SQLite Storage

As a **developer**,
I want GET /api/v1/checkpoints/{thread_id} to list all persisted LangGraph checkpoints for a given run thread,
So that the frontend can display a checkpoint timeline and the replay endpoint knows which state to restore.

**Acceptance Criteria:**

**Given** a completed analysis run with thread_id exists and SqliteSaver is configured
**When** GET /api/v1/checkpoints/{thread_id} is called
**Then** it returns an ordered array of checkpoints: [{checkpoint_id, thread_id, node_name, created_at, llm_params_snapshot}]
**And** each checkpoint represents a node boundary (after scraper, after analyzer, after forecaster, after each cyclic debate turn)
**And** the SQLite checkpointer stores state without data corruption across backend restarts (NFR6)
**And** if no checkpoints exist for thread_id, it returns an empty array (HTTP 200) not an error
**And** the endpoint responds in under 300ms

### Story 5.2: Replay API Endpoint with Parameter Override

As a **researcher**,
I want to call POST /api/v1/replay with a checkpoint_id and new LLM parameters, and have the pipeline re-execute from that node forward,
So that I can test how different temperature or prompt versions change the outcome — without re-scraping or re-embedding the source content.

**Acceptance Criteria:**

**Given** a valid checkpoint_id exists and POST /api/v1/replay is called with {checkpoint_id, llm_params: {temperature, top_p, prompt_version}}
**When** the replay executes
**Then** LangGraph restores state from checkpoint_id and executes only the nodes AFTER that checkpoint (NFR6 — no redundant Qdrant ingestion)
**And** the overridden llm_params are written to runs.db as a new replay run record with parent_run_id reference (NFR5)
**And** replay events stream via WebSocket using the same event schema as a fresh run
**And** the API returns {replay_run_id, thread_id} (HTTP 202) immediately without blocking
**And** if checkpoint_id is invalid, it returns HTTP 404 with {"detail": "Checkpoint not found", "code": "CHECKPOINT_NOT_FOUND"}

### Story 5.3: Time Travel UI — Checkpoint Browser & Replay Controls

As a **researcher**,
I want a Time Travel panel that shows all checkpoints as a visual timeline and lets me select one, adjust LLM parameters, and trigger a replay — then see the updated results in the same dashboard,
So that I can quickly compare how parameter changes affect the forecast output without incurring new scraping costs.

**Acceptance Criteria:**

**Given** a completed analysis run exists with at least 3 checkpoints
**When** the user opens the "Time Travel" section
**Then** all checkpoints are displayed as a vertical timeline: node name, timestamp, and a summary of the state at that point
**And** clicking a checkpoint selects it (highlighted with cyan accent border)
**And** a parameter panel appears below the timeline showing editable fields: temperature (0.0–1.0 slider), top_p (0.0–1.0 slider), prompt_version (dropdown of available versions)
**And** clicking "Replay from Here" calls POST /api/v1/replay and connects to the new WebSocket stream
**And** replay results populate the same dashboard charts and summary cards (overwriting current results)
**And** a "Replaying from: [node_name] checkpoint" banner is shown during replay so the user knows it is not a fresh run
**And** after replay completes, a cost indicator shows: "Replay cost: ~0 scraping tokens saved" confirming RAG was not re-invoked
