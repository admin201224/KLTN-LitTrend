# Story 1.1: Project Bootstrap & Environment Setup

Status: done

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **developer/operator**,
I want a fully initialized project with all dependencies installed, folder structure established, and a validated startup sequence,
So that I can start the backend and all services with a single command and confirm the system is operational.

## Acceptance Criteria

1. **Given** the developer clones the repo and copies `.env.example` to `.env` with valid API keys
2. **When** they run `docker run -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant` then `uv run fastapi dev backend/main.py`
3. **Then** the FastAPI server starts successfully on port 8000 with no errors
4. **And** `GET /api/v1/health/qdrant` returns `{"status": "connected"}` (HTTP 200)
5. **And** startup logs confirm all env vars (OPENAI_API_KEY, LANGSMITH_API_KEY, QDRANT_URL, etc.) are loaded and validated via pydantic-settings
6. **And** if any required env var is missing, the server exits immediately with a clear error message (fail-fast)
7. **And** the layered folder structure exists: `backend/app/api/`, `backend/app/services/`, `backend/app/agents/`, `backend/app/graph/`

## Tasks / Subtasks

- [x] Project directory initialization
  - [x] Initialize `uv` project
  - [x] Install dependencies: fastapi, langgraph, langchain-qdrant, qdrant-client, langsmith, python-dotenv, pydantic-settings, and pytest/httpx for dev
- [x] Folder structure creation
  - [x] Create `backend/app/api/` with `routes/` and `router.py` placeholder
  - [x] Create `backend/app/services/`
  - [x] Create `backend/app/agents/`
  - [x] Create `backend/app/graph/`
  - [x] Create `backend/app/core/` and add `config.py` using `pydantic-settings`
- [x] Fast API bootstrap
  - [x] Create `backend/main.py` with FastAPI initialization and StaticFiles mount
  - [x] Create `/api/v1/health/qdrant` endpoint mapping
- [x] Environment configuration
  - [x] Create `.env.example` with required variables (`OPENAI_API_KEY`, `LANGSMITH_API_KEY`, `QDRANT_URL`).

### Review Findings

- [x] [Review][Patch] Synchronous blocking in asynchronous route handler [`backend/app/api/router.py`]
- [x] [Review][Patch] Resource exhaustion / inefficient instantiation on every request [`backend/app/api/router.py`]
- [x] [Review][Patch] Information disclosure via overly broad exception catching [`backend/app/api/router.py`]
- [x] [Review][Patch] Missing timeout bounds on external dependency call [`backend/app/api/router.py`]
- [x] [Review][Patch] Flaky/False-positive test assertions [`tests/test_health.py`]
- [x] [Review][Patch] HTTP 200 response returned for failed health check [`backend/app/api/router.py`]
- [x] [Review][Patch] Unused dependency import [`tests/test_health.py`]
- [x] [Review][Patch] Missing validation confirmation log on startup [`backend/main.py`]
- [x] [Review][Patch] Incomplete layered folder structure (missing __init__.py markers for empty folders)

### Review Findings (Round 2)

- [x] [Review][Patch] Global Configuration Initialization Causes Import-Time Crashes (Test bypass) [`backend/app/core/config.py`]
- [x] [Review][Patch] Unsafe Async Client Instantiation Outside of Event Loop [`backend/app/api/router.py`]
- [x] [Review][Patch] Broad Exception Handling Masks Specific Connection Issues [`backend/app/api/router.py`]
- [x] [Review][Patch] TestClient Instantiated at Module Scope [`tests/test_health.py`]
- [x] [Review][Patch] Incomplete Environment Variable Logging [`backend/main.py`]
- [x] [Review][Patch] Resource Leak Due to Missing Teardown in Lifespan [`backend/main.py`]

## Dev Notes

- **Technical Stack:** Python 3.12+ (async-native), FastAPI, `uv` managed.
- **Code Structure:** Layered modular backend. Let agent logic live in `backend/app/agents/`, routing in `api/ routes/`, and configurations in `core/`.
- Ensure fail-fast on `.env` reading when booting up.
- Note Docker Qdrant volume requirements.

### Project Structure Notes

- Alignment with unified project structure: yes, as defined in ARCH-1 and ARCH-2. Ensure adherence to `backend/app/*` layers.

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Architectural Decisions Provided by Starter]
- [Source: _bmad-output/planning-artifacts/epics.md#Epic 1: Foundation & Operational Infrastructure]

## Dev Agent Record

### Agent Model Used

Gemini 3.1 Pro (Low)

### Debug Log References

### Completion Notes List

- ✅ Initialized `uv` project and configured `pyproject.toml`
- ✅ Installed all required dependencies and dev dependencies (pytest, httpx, pytest-asyncio)
- ✅ Scaffolded backend structure under `backend/` and `backend/app/`
- ✅ Added robust environment config loader `Settings` in `backend.app.core.config`
- ✅ Configured Qdrant health check endpoint resolving from `backend.app.api.router`
- ✅ Unit tests implemented for config and health check logic, ensuring regression safety
- ✅ Fast-fail is working correctly via Pydantic Validation Errors on start up

### File List

- `backend/main.py`
- `backend/app/api/router.py`
- `backend/app/core/config.py`
- `tests/test_health.py`
- `tests/test_config.py`
- `.env.example`
- `.env`
