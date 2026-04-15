---
stepsCompleted: [1, 2, 3, 4]
inputDocuments:
  - prd.md
  - product-brief-LitTrendAI.md
  - product-brief-LitTrendAI-distillate.md
  - ux-design-specification.md
  - research/technical-multi-agent-literature-trend-analyzer-research-2026-04-07.md
workflowType: 'architecture'
project_name: 'KLTN - LitTrend AI'
user_name: 'Linh'
date: '2026-04-13'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

---

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**

| # | Capability | Architectural Implication |
|---|---|---|
| FR-01 | **Input Ingestion** | Accept URL or raw text; validate and route to Scraper agent |
| FR-02 | **3-Agent Pipeline** | LangGraph StateGraph with 3 specialized nodes: Scraper → Analyzer → Forecaster |
| FR-03 | **Cyclic Debate Logic** | Conditional edges with `max_retries` circuit breakers on all cyclic paths |
| FR-04 | **RAG / Vector Memory** | Qdrant as shared agent memory; embedding pipeline required pre-retrieval |
| FR-05 | **Model Tiering** | Router/dispatcher layer: SLM (Llama-3-8B) for extraction; Frontier LLM (Claude 3.5 Sonnet) for synthesis |
| FR-06 | **Live Log Streaming** | WebSocket server synced to LangGraph execution lifecycle |
| FR-07 | **Time-Travel Replay** | LangGraph checkpoint persistence (SqliteSaver or PostgresSaver); node-level replay API |
| FR-08 | **5-Chart Visualization** | Structured JSON output schema from Forecaster → consumed by frontend chart library |
| FR-09 | **Report Export** | Server-side or client-side PDF generation from structured output data |
| FR-10 | **LangSmith Observability** | LangSmith callback injected as middleware across all LangGraph nodes |
| FR-11 | **Debate History Tab** | Async persistence of agent message logs to storage; retrieved on demand |
| FR-12 | **Qdrant Status Badge** | Health check endpoint pinged from frontend on load |

**Non-Functional Requirements:**

| NFR | Requirement | Architectural Impact |
|---|---|---|
| **Performance** | < 300s full pipeline for 50k-word novel | Async execution, non-blocking I/O, streaming output |
| **Cost Control** | ≥ 85% tasks use SLM; token budget enforced | Mandatory model routing layer; per-node token logging |
| **Reproducibility** | Same params → bounded/identical output | Run metadata log: Temperature, Top_P, Prompt version, input hash per run |
| **Observability** | 100% LangSmith tracing | Callback/middleware at every LangGraph node — not optional |
| **Hallucination Mitigation** | 0% infinite loops | Hard `max_retries` on all cyclic edges |
| **Fair Use Compliance** | No verbatim text output in reports | Output sanitization layer before report generation |
| **Crawl Ethics** | robots.txt compliance + rate limiting | Rate limiter built into Scraper agent; user-agent disclosure |
| **Data Integrity** | Clean RAG corpus | Ingestion validation/cleaning pipeline before Qdrant embedding |

**Scale & Complexity:**

- **Primary domain:** Full-Stack AI System — Python Backend + TypeScript/JavaScript Web Frontend
- **Complexity level:** 🔴 HIGH
- **Estimated architectural components:** 8–10 distinct modules

| Complexity Indicator | Status |
|---|---|
| Real-time streaming (WebSocket) | ✅ Required |
| Stateful orchestration with checkpoint/replay | ✅ Required |
| Multi-system integration (Qdrant + LangSmith + Multi-LLM APIs) | ✅ Required |
| Async long-running job (<300s, non-blocking UI) | ✅ Required |
| Full data pipeline (Scrape → Clean → Chunk → Embed → Retrieve) | ✅ Required |
| Dual-audience UI (Business view + Technical debug view) | ✅ Required |
| Server-side report generation (PDF) | ✅ Required |

### Technical Constraints & Dependencies

- **LangGraph** is the core orchestration engine — determines state schema, node topology, and checkpoint storage backend. All agent logic must conform to LangGraph's `StateGraph` and `Annotation` primitives.
- **Qdrant** is the shared agent memory and RAG retrieval layer — must be healthy before any pipeline execution begins; health check required at app startup.
- **Dual LLM Provider dependency** — an abstraction layer is mandatory for model routing (SLM vs. Frontier LLM), enabling future model swaps without pipeline rewrites.
- **LangSmith** — requires API key injection and callback registration across all nodes; tracing must be treated as infrastructure-level, not feature-level.
- **Scraping constraints** — robots.txt compliance and rate limiting create an unavoidable latency floor in the Scraper node; this is a pipeline performance bottleneck.
- **Desktop-first (1280px+, no mobile)** — reduces responsive complexity but requires high-fidelity chart rendering at large viewport sizes.
- **Greenfield project** — no legacy system migration concerns; architecture can be designed from scratch with full technology freedom.

### Cross-Cutting Concerns Identified

| Concern | Scope | Description |
|---|---|---|
| **State Management** | Backend-wide | LangGraph checkpoint schema must be consistent — underpins both Time-Travel and Debate History |
| **Observability** | Full-stack | LangSmith callbacks must be injected at every node as a first-class concern, not an afterthought |
| **Error Handling** | Backend-wide | Circuit breakers, timeout handling, and graceful degradation required at every agent boundary |
| **Cost Accounting** | Backend-wide | Token usage must be logged per node/agent to validate that Model Tiering is actually controlling costs |
| **Streaming Architecture** | Frontend + Backend | WebSocket session lifecycle must be tightly synchronized with LangGraph execution lifecycle |
| **Data Provenance** | Backend-wide | Every run must persist: input hash, LLM params, prompt version, output — enabling reproducibility audits |
| **Output Schema Contract** | Backend ↔ Frontend | Forecaster output JSON schema is a hard contract between backend and frontend chart rendering |

---

## Starter Template Evaluation

### Primary Technology Domain

Full-Stack AI System — Python async backend serving a Vanilla JS/HTML/CSS frontend from a single server process, driven by LangGraph orchestration. No traditional CLI starter template applies; the project structure is purpose-designed for this architecture.

### Starter Options Considered

| Option | Description | Verdict |
|---|---|---|
| **Flat structure** (`main.py` + `index.html`) | All-in-one prototype layout | ❌ Not scalable; breaks at agent complexity |
| **Modular FastAPI + Static Frontend** | Layered backend, FastAPI serves static files | ✅ Selected |
| **Microservices + Docker Compose** | Separate containers per service | ❌ Overkill for thesis scope; adds ops burden |

### Selected Starter: Modular FastAPI + Vanilla JS Monorepo

**Rationale for Selection:**
This structure places all code in a single repository, with the FastAPI backend serving the static frontend via `StaticFiles`. This eliminates CORS complexity, requires only one server process to start the demo, and cleanly separates backend agent logic from frontend rendering. The modular `app/` layout allows each concern (agents, graph, services, API) to evolve independently without restructuring.

**Initialization Commands:**

```bash
# Initialize project with uv (modern Python package manager)
uv init littrend-ai
cd littrend-ai

# Core backend dependencies
uv add "fastapi[standard]"          # FastAPI + uvicorn + pydantic
uv add langgraph                    # Multi-agent orchestration
uv add langchain-qdrant             # Qdrant vector store integration
uv add "qdrant-client>=1.17.1"      # Qdrant Python client
uv add langsmith                    # Observability & tracing
uv add python-dotenv                # .env config loading
uv add pydantic-settings            # Type-safe settings management

# PDF export (choose one)
uv add weasyprint                   # HTML→PDF (CSS-faithful)
# OR: uv add reportlab              # Programmatic PDF

# Dev dependencies 
uv add --dev pytest httpx           # Testing

# Run backend
uv run fastapi dev backend/main.py
```

**Project Structure:**

```
littrend-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── analysis.py     # POST /analyze, WebSocket /ws/{thread_id}
│   │   │   │   ├── history.py      # GET /history, GET /history/{run_id}
│   │   │   │   ├── checkpoints.py  # GET /checkpoints, POST /replay
│   │   │   │   └── health.py       # GET /health/qdrant
│   │   │   └── router.py           # APIRouter aggregator
│   │   ├── agents/
│   │   │   ├── scraper.py          # Scraper agent node
│   │   │   ├── analyzer.py         # Literary Analyzer agent node
│   │   │   └── forecaster.py       # Economic Forecaster agent node
│   │   ├── graph/
│   │   │   ├── state.py            # LangGraph State schema (Annotation)
│   │   │   ├── graph.py            # StateGraph definition, edges, compilation
│   │   │   └── checkpointer.py     # SqliteSaver setup & thread management
│   │   ├── services/
│   │   │   ├── model_router.py     # SLM vs Frontier LLM dispatch logic
│   │   │   ├── rag.py              # Qdrant ingestion & retrieval
│   │   │   ├── report.py           # PDF/CSV generation
│   │   │   └── run_store.py        # Run metadata persistence (params, hash)
│   │   └── core/
│   │       ├── config.py           # pydantic-settings (API keys, URLs)
│   │       └── observability.py    # LangSmith callback setup
│   └── main.py                     # FastAPI app, StaticFiles mount, lifespan
├── frontend/
│   ├── index.html                  # Main dashboard (from ux-design-directions.html)
│   ├── css/
│   │   └── styles.css
│   └── js/
│       ├── api.js                  # WebSocket client + REST calls
│       ├── charts.js               # Chart.js rendering logic
│       └── app.js                  # Main UI state & event handlers
├── data/
│   └── checkpoints.db              # SQLite checkpoint store (gitignored)
├── .env                            # API keys (gitignored)
├── .env.example                    # Template for env vars
├── pyproject.toml                  # uv-managed dependencies
└── README.md
```

**Architectural Decisions Provided by Starter:**

**Language & Runtime:**
Python 3.12+ (async-native). All agent nodes use `async def`. FastAPI's ASGI server (uvicorn) handles concurrent WebSocket connections without threading.

**Streaming Solution:**
WebSocket primary (`/ws/{thread_id}`) using LangGraph `graph.astream(..., version="v2")`. Each `StreamPart` event from LangGraph is serialized as JSON and pushed directly to the frontend via `websocket.send_json()`. SSE (`StreamingResponse`) available as fallback.

**Checkpoint Backend:**
`SqliteSaver` for development and thesis demo (zero infrastructure setup). Swap path to `PostgresSaver` exists in `checkpointer.py` for production scale.

**Build Tooling:**
`uv` — single tool for venv creation, dependency locking (`uv.lock`), and running (`uv run`). No `pip`, no `conda`, no separate `virtualenv` management.

**Frontend Hosting:**
FastAPI `StaticFiles` mounts `frontend/` at the root path. No Nginx, no CORS, no separate dev server needed. One `uv run fastapi dev backend/main.py` command starts everything.

**Testing Framework:**
`pytest` + `httpx.AsyncClient` for API integration tests. No frontend test infrastructure needed for thesis scope.

**Code Organization:**
Layered architecture: `api/` (thin route handlers) → `services/` (business logic) → `agents/` + `graph/` (LangGraph domain). Agents are pure async functions; all orchestration lives in `graph/graph.py`.

**Development Experience:**
FastAPI auto-reload via `fastapi dev`. `pydantic-settings` validates all env vars at startup — missing API keys fail fast with clear error messages rather than silent runtime failures.

> **Note:** Project initialization using the commands above should be the first implementation story (Epic 1, Story 1).

---

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
- Embedding model: local MiniLM (offline-capable, zero API cost)
- Run metadata & checkpoint storage: SQLite (single-file, zero-infra)
- Streaming communication: WebSocket primary, SSE available as fallback
- Output schema contract: structured JSON from Forecaster → Chart.js frontend

**Important Decisions (Shape Architecture):**
- No authentication for MVP (single-user thesis demo)
- Frontend JS: ES Modules with 3 dedicated files (no bundler)
- Chart library: Chart.js (already proven in UX prototype)

**Deferred Decisions (Post-MVP):**
- Multi-user authentication (post-thesis B2B SaaS phase)
- PostgreSQL checkpointer swap (if scaling beyond local demo)
- Cloud deployment / CI-CD pipeline

---

### Data Architecture

| Decision | Choice | Version / Model | Rationale |
|---|---|---|---|
| **Embedding Model** | `sentence-transformers` — `all-MiniLM-L6-v2` | Latest via `uv add sentence-transformers` | Local inference: zero API cost, fully offline for thesis defense, fast on CPU |
| **Vector Store** | Qdrant (Docker local) | `qdrant/qdrant` Docker image; `qdrant-client >= 1.17.1` | Shared agent memory; persistent storage via Docker volume |
| **Checkpoint Storage** | SQLite via LangGraph `SqliteSaver` | Built into `langgraph` | Single-file persistence for graph state; supports Time-Travel replay |
| **Run Metadata Storage** | SQLite (`data/runs.db`) | Same SQLite file as checkpoints | Stores: run_id, input_hash, LLM params, prompt version, token counts per node |
| **Ingestion Pipeline** | Custom chunking → MiniLM embed → Qdrant upsert | — | Text extracted from URL/file → cleaned → chunked (512 tokens) → embedded → stored |

**Embedding Integration Pattern:**
```python
# backend/app/services/rag.py
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

embedder = SentenceTransformer('all-MiniLM-L6-v2')  # downloaded on first run, cached locally

def embed_and_store(chunks: list[str], collection: str) -> None:
    vectors = embedder.encode(chunks).tolist()
    # upsert to Qdrant...
```

---

### Authentication & Security

| Decision | Choice | Rationale |
|---|---|---|
| **Authentication** | None (MVP) | Single-user thesis demo; trọng tâm là MAS logic và CPS metrics, not auth |
| **API Key Management** | `.env` + `pydantic-settings` | All LLM API keys & LangSmith key loaded at startup; fail-fast if missing |
| **Frontend Security** | No API keys in frontend JS | Backend proxies all LLM calls; frontend only speaks to localhost FastAPI |
| **Input Validation** | Pydantic schemas on all POST bodies | Prevent malformed input reaching agent pipeline |

---

### API & Communication Patterns

**REST Endpoints:**

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/v1/analyze` | Submit novel URL/text → returns `run_id` + `thread_id` |
| `WebSocket` | `/ws/{thread_id}` | Real-time agent event stream (LangGraph `astream v2`) |
| `GET` | `/api/v1/runs` | List all past runs (Debate History tab) |
| `GET` | `/api/v1/runs/{run_id}` | Full detail of one run (messages, metadata, charts data) |
| `GET` | `/api/v1/checkpoints/{thread_id}` | List LangGraph checkpoints for Time-Travel UI |
| `POST` | `/api/v1/replay` | Trigger Time-Travel replay with new params from a checkpoint |
| `GET` | `/api/v1/health/qdrant` | Qdrant connectivity check → powers status badge |

**WebSocket Event Schema (from LangGraph → Frontend):**
```json
{
  "type": "agent_message" | "node_start" | "node_complete" | "pipeline_done" | "error",
  "agent": "scraper" | "analyzer" | "forecaster",
  "content": "...",
  "timestamp": "ISO8601",
  "token_count": 0,
  "model_used": "SLM" | "frontier"
}
```

**Error Handling Standard:** All errors return `{"detail": "...", "code": "ERROR_CODE"}` with appropriate HTTP status codes. WebSocket errors emit `{"type": "error", ...}` before connection close.

---

### Frontend Architecture

| Decision | Choice | Rationale |
|---|---|---|
| **Module System** | Native ES Modules (`type="module"`) | No bundler needed; clean imports; modern browser support; fits Single-page no-framework approach |
| **File Structure** | `api.js` / `charts.js` / `app.js` | Separation of concerns: network layer, visualization layer, UI state/event layer |
| **Chart Library** | Chart.js (CDN or local) | Already proven in UX prototype; handles Radar (sentiment), Line (LSTM forecast), Bar (YoY), Scatter (Leaderboard) |
| **State Management** | Vanilla JS module-level state + DOM | No framework overhead; sufficient for single-page app with fixed view structure |
| **WebSocket Client** | Native browser `WebSocket` API | Zero dependencies; handles reconnection logic in `api.js` |
| **CSS Architecture** | Single `styles.css` with CSS custom properties | Design tokens via `--var`; matches glassmorphism dark-mode aesthetic from UX spec |

**Frontend Module Responsibilities:**
```
api.js      — WebSocket lifecycle, REST fetch wrappers, event emitter to app.js
charts.js   — Chart.js instance management, data update methods, chart config
app.js      — UI state machine, DOM event handlers, wires api.js ↔ charts.js
```

---

### Infrastructure & Deployment

| Decision | Choice | Rationale |
|---|---|---|
| **Deployment Target** | Local machine (thesis defense) | No cloud needed; `uv run fastapi dev` + Docker Qdrant |
| **Qdrant Deployment** | Docker: `docker run -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant` | Single command; persistent volume; no K8s complexity |
| **Backend Start** | `uv run fastapi dev backend/main.py` | Hot-reload during development; single command |
| **Environment Management** | `.env` file (gitignored) + `.env.example` (committed) | Standard practice; clear onboarding for demo setup |
| **Logging** | Python `logging` module (structured) + LangSmith | Console logs for local dev; LangSmith for agent trace observability |
| **CI/CD** | None for MVP | Thesis scope; manual run sufficient |

---

### Decision Impact Analysis

**Implementation Sequence (order matters for dependencies):**
1. Project init (`uv init`, dependencies, folder structure)
2. Core config (`config.py`, `.env.example`, `observability.py`)
3. LangGraph state schema + graph definition (`state.py`, `graph.py`)
4. Qdrant setup + RAG service (`rag.py` with MiniLM embedder)
5. Agent nodes (`scraper.py` → `analyzer.py` → `forecaster.py`)
6. Model router (`model_router.py`)
7. WebSocket endpoint + FastAPI app (`main.py`, `analysis.py`)
8. Run store + checkpoint API (`run_store.py`, `checkpoints.py`)
9. Frontend: `api.js` WebSocket client
10. Frontend: `charts.js` + `app.js` + `index.html`
11. Report generation (`report.py`, PDF export)

**Cross-Component Dependencies:**
- `state.py` must be finalized before any agent node can be written
- `rag.py` (MiniLM embedder init) must succeed before Scraper node can embed content
- WebSocket endpoint lifecycle is tightly coupled to LangGraph `astream` execution
- `charts.js` depends on a stable JSON schema from Forecaster output — this schema is a hard contract
- `run_store.py` must log params before pipeline starts (not after) to capture reproducibility data
